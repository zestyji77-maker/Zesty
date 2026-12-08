#!/usr/bin/env python3
"""Zesty Bot Web — Railway Flask control center wrapping bot_core."""
import os, sys, json, time, threading, queue, traceback, asyncio
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, jsonify, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
ACCOUNTS_FILE = DATA_DIR / "accounts.json"
CONFIG_FILE = DATA_DIR / "config.json"
LOG_FILE = DATA_DIR / "bot.log"

# Make bot_core importable
sys.path.insert(0, str(BASE_DIR))

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "zesty-bot-web-2024")

DEFAULT_CONFIG = {
    "region": "BD",
    "clan_id": "3107973860",
    "bot_count": 4,
    "access_key": "zestyx64",
    "bio_text": "[B][C][00FF00]YT, TT & TG: @zestyji",
}

state = {
    "running": False,
    "generating": False,
    "logs": [],
    "accounts": [],
    "status": "idle",
    "started_at": None,
    "config": dict(DEFAULT_CONFIG),
    "last_error": None,
}

log_lock = threading.Lock()
run_lock = threading.Lock()
_bot_thread = None
_bot_loop = None
_stop_flag = threading.Event()


def load_config():
    if CONFIG_FILE.exists():
        try:
            cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            state["config"].update({k: cfg[k] for k in DEFAULT_CONFIG if k in cfg})
        except Exception:
            pass
    return state["config"]


def save_config():
    CONFIG_FILE.write_text(json.dumps(state["config"], indent=2), encoding="utf-8")


def load_accounts():
    if ACCOUNTS_FILE.exists():
        try:
            data = json.loads(ACCOUNTS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                state["accounts"] = data
                return data
        except Exception:
            pass
    state["accounts"] = []
    return []


def save_accounts(accs):
    state["accounts"] = accs
    ACCOUNTS_FILE.write_text(json.dumps(accs, indent=2), encoding="utf-8")


def push_log(msg, level="info"):
    row = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "level": level,
        "msg": str(msg)[:800],
    }
    with log_lock:
        state["logs"].append(row)
        state["logs"] = state["logs"][-400:]
        try:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(f"[{row['time']}] {level.upper()} {row['msg']}\n")
        except Exception:
            pass


class _UIProxy:
    """Redirect bot ui_log / prints into dashboard log buffer."""
    def write(self, s):
        s = (s or "").rstrip()
        if s:
            push_log(s, "info")
    def flush(self):
        pass


def _run_bot_async(region, clan_id, bot_count):
    global _bot_loop
    try:
        import bot_core as bc

        # inject env for bot_core
        os.environ["FF_BOT_REGION"] = str(region)
        os.environ["FF_BOT_CLAN"] = str(clan_id)
        os.environ["FF_BOT_COUNT"] = str(bot_count)
        os.environ["FF_BOT_GENERATED"] = "0"
        bc.target_clan_id = int(clan_id)
        try:
            bc.GEN_COUNT = int(bot_count)
        except Exception:
            pass

        # point accounts path into data/
        acc_path = str(ACCOUNTS_FILE)

        async def _wrapped():
            push_log(f"Bot boot region={region} clan={clan_id} count={bot_count}", "success")
            # monkeypatch save/load paths if functions exist
            if hasattr(bc, "save_accounts_json"):
                _orig_save = bc.save_accounts_json
                def _save(accounts, path="accounts.json"):
                    return _orig_save(accounts, acc_path)
                bc.save_accounts_json = _save
            if hasattr(bc, "load_accounts"):
                _orig_load = bc.load_accounts
                def _load(path="accounts.json"):
                    return _orig_load(acc_path)
                bc.load_accounts = _load

            # generate if needed
            if not ACCOUNTS_FILE.exists() or not json.loads(ACCOUNTS_FILE.read_text() or "[]"):
                push_log("Generating guest accounts...", "info")
                gv, rv, lu, gop1, gop2, sign, f106 = await bc.update()
                if not gop1 or not lu or not gv:
                    raise RuntimeError("version update() failed")
                if not lu.endswith("/"):
                    lu += "/"
                await bc.generate_accounts(gv, rv, lu, gop1, region=region, path=acc_path)
                push_log("Accounts generated", "success")
            else:
                push_log(f"Using existing accounts file ({ACCOUNTS_FILE})", "info")

            # load accounts for main
            accounts = bc.load_accounts(acc_path)
            if not accounts:
                raise RuntimeError("No accounts available")
            state["accounts"] = [
                {"uid": a[0], "password": a[1]} if isinstance(a, (list, tuple)) else a
                for a in accounts
            ]
            save_accounts(state["accounts"])

            # call main pieces
            game_version, release_version, login_url, gop_url_1, gop_url_2, vercfg_sign, field_106 = await bc.update()
            if not login_url.endswith("/"):
                login_url += "/"
            shared = {
                "all_account_ids": [uid for uid, _ in accounts],
                "leader_uid": accounts[0][0],
                "online_events": {},
                "all_joined": asyncio.Event(),
                "account_id_map": {},
                "cycle_done": {},
            }
            tasks = [
                asyncio.create_task(bc.run_account(
                    uid, pwd,
                    game_version, release_version, login_url,
                    gop_url_1, vercfg_sign, field_106,
                    shared
                ))
                for uid, pwd in accounts
            ]
            push_log(f"Running {len(tasks)} accounts", "success")
            state["status"] = "running"
            state["started_at"] = time.time()

            # cancel-friendly gather
            while not _stop_flag.is_set():
                done, pending = await asyncio.wait(tasks, timeout=1.0, return_when=asyncio.FIRST_COMPLETED)
                if done:
                    for d in done:
                        try:
                            exc = d.exception()
                            if exc:
                                push_log(f"account task error: {exc}", "error")
                        except Exception:
                            pass
                    # if all done, break
                    if not pending:
                        break
                    tasks = list(pending)
            for t in tasks:
                t.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            push_log("Bot loop stopped", "warning")
            state["status"] = "stopped"
            state["running"] = False

        _bot_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(_bot_loop)
        # redirect stdout prints from bot into log
        old_out, old_err = sys.stdout, sys.stderr
        sys.stdout = _UIProxy()
        sys.stderr = _UIProxy()
        try:
            _bot_loop.run_until_complete(_wrapped())
        finally:
            sys.stdout, sys.stderr = old_out, old_err
            try:
                _bot_loop.close()
            except Exception:
                pass
            _bot_loop = None
    except Exception as e:
        push_log(f"BOT FATAL: {e}", "error")
        push_log(traceback.format_exc(), "error")
        state["last_error"] = str(e)
        state["status"] = "error"
        state["running"] = False


def start_bot():
    global _bot_thread
    with run_lock:
        if state["running"]:
            return False, "already running"
        load_config()
        cfg = state["config"]
        _stop_flag.clear()
        state["running"] = True
        state["status"] = "starting"
        state["last_error"] = None
        _bot_thread = threading.Thread(
            target=_run_bot_async,
            args=(cfg["region"], cfg["clan_id"], int(cfg["bot_count"])),
            daemon=True,
            name="zesty-bot",
        )
        _bot_thread.start()
        push_log("Start requested", "success")
        return True, "started"


def stop_bot():
    global _bot_thread
    with run_lock:
        if not state["running"]:
            return False, "not running"
        _stop_flag.set()
        state["status"] = "stopping"
        push_log("Stop requested", "warning")
        # best-effort: cancel loop tasks
        if _bot_loop and _bot_loop.is_running():
            try:
                for task in asyncio.all_tasks(_bot_loop):
                    _bot_loop.call_soon_threadsafe(task.cancel)
            except Exception:
                pass
        state["running"] = False
        state["status"] = "stopped"
        return True, "stopped"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/ping")
def api_ping():
    return jsonify({"ok": True, "status": state["status"], "ts": time.time()})


@app.route("/api/state")
def api_state():
    load_accounts()
    return jsonify({
        "ok": True,
        "running": state["running"],
        "status": state["status"],
        "started_at": state["started_at"],
        "config": state["config"],
        "accounts": state["accounts"],
        "account_count": len(state["accounts"]),
        "last_error": state["last_error"],
        "logs": state["logs"][-150:],
    })


@app.route("/api/logs")
def api_logs():
    return jsonify({"ok": True, "logs": state["logs"][-200:]})


@app.route("/api/logs/clear", methods=["POST"])
def api_logs_clear():
    with log_lock:
        state["logs"] = []
    return jsonify({"ok": True})


@app.route("/api/config", methods=["GET", "POST"])
def api_config():
    if request.method == "GET":
        return jsonify({"ok": True, "config": load_config()})
    body = request.get_json(force=True, silent=True) or {}
    cfg = load_config()
    for k in ("region", "clan_id", "bot_count", "bio_text"):
        if k in body and body[k] is not None:
            cfg[k] = body[k]
    try:
        cfg["bot_count"] = max(1, min(20, int(cfg["bot_count"])))
    except Exception:
        cfg["bot_count"] = 4
    cfg["clan_id"] = str(cfg["clan_id"]).strip()
    state["config"] = cfg
    save_config()
    push_log(f"Config updated region={cfg['region']} clan={cfg['clan_id']} count={cfg['bot_count']}", "info")
    return jsonify({"ok": True, "config": cfg})


@app.route("/api/accounts")
def api_accounts():
    return jsonify({"ok": True, "accounts": load_accounts()})


@app.route("/api/accounts/clear", methods=["POST"])
def api_accounts_clear():
    save_accounts([])
    try:
        if ACCOUNTS_FILE.exists():
            ACCOUNTS_FILE.unlink()
    except Exception:
        pass
    push_log("Accounts cleared", "warning")
    return jsonify({"ok": True})


@app.route("/api/start", methods=["POST"])
def api_start():
    body = request.get_json(force=True, silent=True) or {}
    key = str(body.get("key") or request.headers.get("X-Access-Key") or "")
    if key != state["config"].get("access_key", "zestyx64"):
        return jsonify({"ok": False, "error": "invalid key"}), 401
    # optional live config override
    if body.get("region"):
        state["config"]["region"] = body["region"]
    if body.get("clan_id"):
        state["config"]["clan_id"] = str(body["clan_id"])
    if body.get("bot_count"):
        try:
            state["config"]["bot_count"] = int(body["bot_count"])
        except Exception:
            pass
    save_config()
    ok, msg = start_bot()
    return jsonify({"ok": ok, "message": msg, "status": state["status"]})


@app.route("/api/stop", methods=["POST"])
def api_stop():
    ok, msg = stop_bot()
    return jsonify({"ok": ok, "message": msg, "status": state["status"]})


@app.route("/api/reset", methods=["POST"])
def api_reset():
    stop_bot()
    save_accounts([])
    try:
        if ACCOUNTS_FILE.exists():
            ACCOUNTS_FILE.unlink()
    except Exception:
        pass
    with log_lock:
        state["logs"] = []
    state["last_error"] = None
    state["status"] = "idle"
    push_log("Full reset", "warning")
    return jsonify({"ok": True})


load_config()
load_accounts()
push_log("Zesty Bot Web ready", "success")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8535"))
    host = os.environ.get("HOST", "0.0.0.0")
    print(f"[WEB] Zesty Bot Web → http://{host}:{port}")
    app.run(host=host, port=port, debug=False, threaded=True)
