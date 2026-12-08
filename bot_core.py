import json, struct, ast, asyncio, aiohttp, urllib3, time, os, sys, ssl, uuid, random, socket, math, hmac, hashlib, string
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from google_play_scraper import app as play_scraper 
from datetime import datetime 
from colorama import Fore, Style, init as colorama_init
from cfonts import render as cfonts_render

import random as _random
import requests as _requests
import httpx as _httpx

sys.dont_write_bytecode = True
urllib3.disable_warnings()
colorama_init()
from message_ids import MESSAGE_ID_TO_NAME 

# ── UI HELPERS ──────────────────────────────────────────────────────────────
B     = Style.BRIGHT
RST   = Style.RESET_ALL
UI_W  = 60

def _ts():
    return datetime.now().strftime("%H:%M:%S")

def ui_log(tag, msg, color=Fore.CYAN, msg_color=Fore.WHITE):
    print(f"{Style.DIM}{Fore.WHITE}{_ts()}{RST} {B}{color}[{tag:^8}]{RST} {B}{msg_color}{msg}{RST}", flush=True)

def ui_box(title, rows, color=Fore.CYAN):
    out = [f"{B}{color}╭─ {title} {'─' * max(2, UI_W - len(title) - 4)}{RST}"]
    for label, value, vc in rows:
        out.append(f"{B}{color}│{RST} {B}{Fore.WHITE}{label:<11}{color}:{RST} {B}{vc}{value}{RST}")
    out.append(f"{B}{color}╰{'─' * (UI_W - 1)}{RST}")
    return "\n".join(out)

def ui_input(label):
    try:
        return input(f"{B}{Fore.MAGENTA}  ╰─➤ {Fore.CYAN}{label} {Fore.WHITE}: {Fore.YELLOW}").strip()
    finally:
        print(RST, end="", flush=True)

def ui_banner():
    art = None
    if cfonts_render:
        try:
            art = cfonts_render("Zesty", font="block", colors=["red", "green"], align="center", space=True)
        except Exception:
            try:
                art = cfonts_render("Zesty")
            except Exception:
                art = None
    if art:
        print(art)
    else:
        print(f"\n{B}{Fore.MAGENTA}{'Z E S T Y':^{UI_W}}{RST}\n")
    print(f"{B}{Fore.YELLOW}{'YT, TT & TG : @zestyji':^{UI_W}}{RST}")
    print(f"{B}{Fore.CYAN}{'─' * UI_W}{RST}")

# ── ACCOUNT GENERATOR CONSTANTS ─────────────────────────────────────────────
GEN_COUNT        = int(os.environ.get("FF_BOT_COUNT", "4") or "4")
GEN_THREADS      = 2
GEN_COOLDOWN     = 15
REGISTER_INTERVAL = 3.0
_register_state  = {"lock": None, "ts": 0.0, "pause_until": 0.0}

AES_KEY = bytes([89,103,38,116,99,37,68,69,117,104,54,37,90,99,94,56])
AES_IV  = bytes([54,111,121,90,68,114,50,50,69,51,121,99,104,106,77,37])

KEYSTREAM = bytes([0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,
                   0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,
                   0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,
                   0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30])

GGRE_RAW = bytes.fromhex(
    "47475245010101006f020000c4b66fe4054ac27c1f34b284fc3e5a762bacd300325b0c3f4b32b826"
    "86d720ad8deebf566f8f761014ee4b11428b28e25d0b50c681667257f9135a394f94619ee4d0728c"
    "326c8957779627d988ba3db73c784bff70cd4e3a60351c64f61b1bc7a952b0287848e249577b3e30"
    "a00d66fc8d879c752c82e83356b679b875a260b4ca42bccfcd4c255c137db110d9af81772ee5858e"
    "897b177b5d09fd6f31aa821c692cef194ee11deaca670a0c73bf4e647fbed765916cc78c3279a53c"
    "5c93986a0d8d5e8571ca1f8c9b32a2de83b0b21e8bf0075c94f6dd45ce924b569960f94c3aa32363"
    "27b9b855ec9d3a1f90b989445f051988f4c7d11d74c1152a3594d0497ac8f8402e348c628a3eeed5"
    "80bfae4a0fad9a4e62183356d07093df04410f7a2c06b00f5d170475d3d807cebb8c120beb8fe84f"
    "d8f740a0d395c8b4dc45e6f8609d41893364b2d1047ccae44a71542a5fd3b49779dda5551527bc74"
    "f7046c2b7044a2552f0320cfa1d4d0d62fe6be29e4e3a2fa6c1d9c7485622f9da6ccc9e8d192c88d"
    "931ee1f6069efd0c55123fab79280f22b9f8ee595941a61a567e0add07fe348cafe09723e41c5e56"
    "5eaf935f47960eba4aa69d67e139c41db70d3edc75d9f0b7f45ecd4375da91462d78b393401b98d8"
    "cb922772cd7c5e4903749362b17dc5ed679c7d5b86fc1f18b15fe42bc7f656623580feb7fdbba32e"
    "c2eefea31d0ee5e4e3ab30b5097545ebac365ced0ddf70280e24b058e79591885ee68c2ae6b627de"
    "be34398041f0e5847b6d95194877ae788346b61ed33cfbff32d16abac6821d88f769e2e3cd50e97d"
    "41f59f1579380816f96cadbad4e16e9639e8e7e5c038fe8ad2c27dd6307f1e278fa1e97f8bd86fe6"
    "2446f2ff2396e170925e994493b4f2090678f4b2c1ce6a89d229730e410f76f1694cfe"
)

HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
API_KEY  = HEX_KEY.encode()

REGION_LANG = {
    "ME": "ar", "IND": "hi", "ID": "id", "VN": "vi", "TH": "th",
    "BD": "bn", "PK": "ur", "TW": "zh", "RU": "ru", "SAC": "es",
    "BR": "pt", "NA": "pt", "SG": "pt", "US": "pt",
}

GEN_DEVICE_MODELS = [
    ("SM-E135F",      "samsung SM-E135F",      "Android 14"),
    ("SM-A125F",      "samsung SM-A125F",      "Android 12"),
    ("SM-A225F",      "samsung SM-A225F",      "Android 13"),
    ("SM-G991B",      "samsung SM-G991B",      "Android 13"),
    ("SM-M325F",      "samsung SM-M325F",      "Android 13"),
    ("Redmi Note 10", "Xiaomi Redmi Note 10",  "Android 12"),
    ("Redmi Note 11", "Xiaomi Redmi Note 11",  "Android 13"),
    ("M2101K7AG",     "Xiaomi M2101K7AG",      "Android 12"),
    ("CPH2219",       "OPPO CPH2219",          "Android 12"),
    ("CPH2365",       "OPPO CPH2365",          "Android 13"),
    ("vivo 1904",     "vivo 1904",             "Android 11"),
    ("V2111",         "vivo V2111",            "Android 12"),
    ("RMX3263",       "realme RMX3263",        "Android 12"),
    ("RMX3511",       "realme RMX3511",        "Android 13"),
    ("moto g(30)",    "motorola moto g(30)",   "Android 12"),
]
GEN_DEVICE_CPUS = ["ARMv7 VFPv3 NEON VMH","ARMv8-A NEON","ARMv7 VFPv3 NEON","ARMv8.2-A NEON"]
GEN_DEVICE_GPUS = ["Adreno (TM) 640","Adreno (TM) 610","Adreno (TM) 619",
                   "Mali-G52","Mali-G57","Mali-G68","Mali-G77","PowerVR Rogue GE8320"]
GEN_DEVICE_MEMS = ["1993","2048","3072","4096","6144"]

# ── RANDOM HTTP CLIENT (aiohttp×2 → requests×2 → httpx×2 → repeat) ─────────
_CLIENT_CYCLE     = ["aiohttp","aiohttp","requests","requests","httpx","httpx"]
_client_cycle_idx = 0
_client_cycle_lock = asyncio.Lock()

def _reg_err(msg):
    ui_log("REG_ERR", msg, Fore.RED, Fore.RED)

async def _next_client():
    global _client_cycle_idx
    async with _client_cycle_lock:
        for _ in range(len(_CLIENT_CYCLE)):
            c = _CLIENT_CYCLE[_client_cycle_idx % len(_CLIENT_CYCLE)]
            _client_cycle_idx += 1
            if c == "aiohttp":                          return "aiohttp"
            if c == "requests" and _requests is not None: return "requests"
            if c == "httpx"    and _httpx    is not None: return "httpx"
        return "aiohttp"

async def _post_random(url, headers, data, timeout_total, timeout_connect, force_client=None):
    client = force_client if force_client else await _next_client()

    if client == "aiohttp":
        try:
            conn = aiohttp.TCPConnector(resolver=aiohttp.ThreadedResolver())
            async with aiohttp.ClientSession(connector=conn) as s:
                async with s.post(url, headers=headers, data=data,
                                  timeout=aiohttp.ClientTimeout(
                                      total=timeout_total, connect=timeout_connect)) as r:
                    return r.status, await r.text()
        except Exception as e:
            _reg_err(f"aiohttp POST failed: {type(e).__name__}: {e}")
            return None, None

    elif client == "httpx" and _httpx is not None:
        try:
            async with _httpx.AsyncClient(
                    timeout=_httpx.Timeout(timeout_total, connect=timeout_connect),
                    follow_redirects=False, verify=False) as s:
                r = await s.post(url, headers=headers, content=data)
                return r.status_code, r.text
        except Exception as e:
            _reg_err(f"httpx POST failed: {type(e).__name__}: {e}")
            return None, None

    elif client == "requests" and _requests is not None:
        def _sync():
            try:
                r = _requests.post(url, headers=headers, data=data,
                                   timeout=(timeout_connect, timeout_total),
                                   verify=False, allow_redirects=False)
                return r.status_code, r.text
            except Exception as e:
                _reg_err(f"requests POST failed: {type(e).__name__}: {e}")
                return None, None
        try:
            return await asyncio.to_thread(_sync)
        except Exception as e:
            _reg_err(f"requests thread failed: {type(e).__name__}: {e}")
            return None, None

    # fallback
    try:
        conn = aiohttp.TCPConnector(resolver=aiohttp.ThreadedResolver())
        async with aiohttp.ClientSession(connector=conn) as s:
            async with s.post(url, headers=headers, data=data,
                              timeout=aiohttp.ClientTimeout(
                                  total=timeout_total, connect=timeout_connect)) as r:
                return r.status, await r.text()
    except Exception as e:
        _reg_err(f"fallback aiohttp POST failed: {type(e).__name__}: {e}")
        return None, None

# ── GENERATOR HELPERS ────────────────────────────────────────────────────────
def gen_generate_device_info():
    model, device_name, android = random.choice(GEN_DEVICE_MODELS)
    return {
        "model": model, "device_name": device_name, "android": android,
        "api":   random.choice([30,31,32,33,34]),
        "build": ''.join(random.choices(string.ascii_uppercase + string.digits, k=6)),
        "cpu":   random.choice(GEN_DEVICE_CPUS),
        "gpu":   random.choice(GEN_DEVICE_GPUS),
        "mem":   random.choice(GEN_DEVICE_MEMS),
        "mac":   ':'.join(f"{random.randint(0,255):02x}" for _ in range(6)),
        "device_id": f"02-{uuid.uuid4()}",
    }

def gen_generate_password():
    return f"Chhetri_{random.randint(100000, 999999)}"

def gen_generate_name():
    korean_letters = ''.join(chr(random.randint(0xAC00, 0xD7A3)) for _ in range(5))
    return "Chhetri_" + korean_letters

def gen_generate_datadome():
    length = random.randint(150, 200)
    chars  = string.ascii_letters + string.digits + "~_-.!*'()"
    return ''.join(random.choices(chars, k=length))

def gen_generate_signature(s):
    return hmac.new(API_KEY, s.encode(), hashlib.sha256).hexdigest()

def _vr(n):
    out = b""
    while True:
        b = n & 0x7F; n >>= 7
        if n: b |= 0x80
        out += bytes([b])
        if not n: return out

def _encode_proto_std(fields):
    out = b""
    for f in sorted(fields.keys()):
        v = fields[f]
        if isinstance(v, bool):        out += _vr((f<<3)|0) + _vr(int(v))
        elif isinstance(v, int):       out += _vr((f<<3)|0) + _vr(v)
        elif isinstance(v, (str,bytes)):
            if isinstance(v, str): v = v.encode()
            out += _vr((f<<3)|2) + _vr(len(v)) + v
    return out

def create_proto(fields): return _encode_proto_std(fields)

def encrypt_aes_gen(data):
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    return cipher.encrypt(pad(data, AES.block_size))

async def _gen_rate_limit():
    st = _register_state
    async with st["lock"]:
        now  = time.monotonic()
        wait = max(REGISTER_INTERVAL - (now - st["ts"]), st["pause_until"] - now)
        if wait > 0:
            await asyncio.sleep(wait)
        st["ts"] = time.monotonic()

async def gen_register_account(password, gop_url, app_version, client_hint=None):
    device   = gen_generate_device_info()
    datadome = gen_generate_datadome()
    payload  = json.dumps(
        {"app_id":100067,"client_type":2,"password":password,"source":2},
        separators=(',',':'))

    sdk_version  = random.choice(["4.0.44","4.0.42","4.0.40","4.0.38","4.0.36","4.0.34"])
    build_num    = random.choice(["2019118525","2019118524","2019118523","2019118522",
                                   "2019118521","2019118520","2019118519","2019118518"])
    lang_rand    = random.choice(["en","en","en","in","id","vi","th"])
    country_rand = random.choice(["GB","US","IN","ID","TH","VN","BD","PK"])

    ua = (f"GarenaMSDK/{sdk_version}({device['model']} ;{device['android']};"
          f"{lang_rand};{country_rand};app {app_version} {build_num};)")

    extra_headers = {}
    if random.random() < 0.5: extra_headers["X-Request-Id"]    = str(uuid.uuid4())
    if random.random() < 0.4: extra_headers["X-Session-Id"]    = uuid.uuid4().hex
    if random.random() < 0.3:
        extra_headers["X-Client-Version"] = f"{random.randint(1,9)}.{random.randint(0,20)}.{random.randint(0,99)}"
    if random.random() < 0.3:
        extra_headers["Accept-Language"]  = random.choice([
            "en-US,en;q=0.9","en-GB,en;q=0.8","en;q=0.9",
            "bn-BD,bn;q=0.9,en;q=0.8","id-ID,id;q=0.9,en;q=0.8"])
    if random.random() < 0.25:
        extra_headers["X-Forwarded-For"]  = ".".join(str(random.randint(1,254)) for _ in range(4))

    headers = {
        "User-Agent":   ua,
        "Cookie":       f"datadome={datadome}",
        "Authorization":f"Signature {gen_generate_signature(payload)}",
        "Accept":       random.choice(["application/json","application/json, text/plain, */*"]),
        "Content-Type": "application/json; charset=utf-8",
        "X-Device-Model": device["device_name"],
        "X-OS-Version": device["android"],
        "X-Device-Id":  device["device_id"],
        "Connection":   random.choice(["keep-alive","Keep-Alive"]),
        "Cache-Control":random.choice(["no-cache","no-store","max-age=0"]),
        **extra_headers,
    }

    url = f"{gop_url.rstrip('/')}/api/v2/oauth/guest:register"
    status, text = await _post_random(
        url, headers, payload,
        timeout_total=random.uniform(12.0,20.0),
        timeout_connect=random.uniform(5.0,10.0),
        force_client=client_hint,
    )
    if status is None or text is None:
        return None, None, device, datadome
    try:
        d = json.loads(text)
        if d.get("code") == 0:
            return status, d["data"]["uid"], device, datadome
        return status, None, device, datadome
    except Exception as e:
        _reg_err(f"register JSON parse failed: {type(e).__name__}: {e}")
        return status, None, device, datadome

async def gen_grant_token(uid, password, gop_url, app_version, device, datadome):
    conn    = aiohttp.TCPConnector(resolver=aiohttp.ThreadedResolver())
    payload = json.dumps({
        "client_id":100067,"client_secret":HEX_KEY,"client_type":2,
        "device_id":device["device_id"],"password":password,
        "response_type":"token","uid":int(uid),
    }, separators=(',',':'))
    ua = (f"GarenaMSDK/4.0.44({device['model']} ;{device['android']};en;GB;"
          f"app {app_version} 2019118525;)")
    headers = {
        "User-Agent":    ua,
        "Cookie":        f"datadome={datadome}",
        "Authorization": f"Signature {gen_generate_signature(payload)}",
        "Accept":        "application/json",
        "Content-Type":  "application/json; charset=utf-8",
        "X-Device-Model":device["device_name"],
        "X-OS-Version":  device["android"],
        "X-Device-Id":   device["device_id"],
    }
    try:
        async with aiohttp.ClientSession(connector=conn) as s:
            url = f"{gop_url}/api/v2/oauth/guest/token:grant"
            async with s.post(url, headers=headers, data=payload,
                              timeout=aiohttp.ClientTimeout(total=15)) as r:
                try:
                    d = json.loads(await r.text())
                    if d.get("code") == 0: return d["data"]
                except Exception: pass
    except Exception: pass
    return None

async def gen_major_register(release_v, access_token, open_id, name, game_version,
                             login_url, lang_code):
    field14 = bytes(ord(c) ^ KEYSTREAM[i % 32] for i, c in enumerate(open_id))
    fields  = {
        "1":name,"2":access_token,"3":open_id,"5":102000007,"6":4,"7":1,
        "13":1,"14":field14,"15":lang_code,"16":1,"20":game_version,
        "21":1,"22":GGRE_RAW,
    }
    proto   = encode_protobuf({int(k):v for k,v in fields.items()})
    payload = encrypt_aes(proto)
    url     = f"{login_url.rstrip('/')}/MajorRegister"
    headers = {
        "Accept":"*/*","Authorization":"Bearer ",
        "Content-Type":"application/x-www-form-urlencoded",
        "ReleaseVersion":f"{release_v}",
        "User-Agent":"UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "X-GA":"v1 1","X-GA-SV":str(int(time.time())),
        "X-Unity-Version":"2018.4.12f1",
    }
    try:
        conn = aiohttp.TCPConnector(resolver=aiohttp.ThreadedResolver())
        async with aiohttp.ClientSession(connector=conn) as s:
            async with s.post(url, headers=headers, data=payload,
                              timeout=aiohttp.ClientTimeout(total=30)) as r:
                content = await r.read()
                if r.status != 200 or not content: return None
                for off in [0, 64]:
                    if off >= len(content): continue
                    try:
                        d = decode_protobuf(content[off:])
                        if d and 3 in d: return d
                    except: pass
                if len(content) % 16 == 0:
                    try:
                        pt = AES.new(AES_KEY, AES.MODE_CBC, AES_IV).decrypt(content)
                        pl = pt[-1]
                        if 1 <= pl <= 16 and all(b == pl for b in pt[-pl:]):
                            pt = pt[:-pl]
                        d = decode_protobuf(pt)
                        if d and 3 in d: return d
                    except: pass
                return None
    except: return None

async def gen_get_payload(access_token, open_id, platform, version, lang_code='en', region='BD'):
    device_id = f"Google|{uuid.uuid4()}"
    base = {
        "3": str(datetime.now())[:-7], "4":"free fire","5":1,
        "7":str(version),
        "8":"Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)",
        "9":"Handheld","10":"Stay Home-Teletalk","11":"CarrierDataNetwork",
        "12":1672,"13":750,"14":"338",
        "15":"ARMv7 VFPv3 NEON | 2002 | 8","16":3702,"17":"Mali-G52",
        "18":"OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8",
        "19":device_id,"20":"103.230.105.1","21":lang_code,
        "22":str(open_id),"23":str(platform),"24":"Handheld",
        "25":"samsung SM-E135F","26":region,"29":str(access_token),"30":1,
        "41":"Stay Home-Teletalk","42":"4G",
        "57":"7428b253defc164018c604a1ebbfebdf",
        "60":52037,"61":12263,"62":3723,"63":3,"64":12391,
        "65":52037,"66":12391,"67":52037,"73":2,
        "74":"/data/app/~~11cX1I9a2OsbN_4l-XiBnQ==/com.dts.freefireth-kdI9kYLF2ST2SRTJZatjvg==/lib/arm",
        "76":1,
        "77":"b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~11cX1I9a2OsbN_4l-XiBnQ==/com.dts.freefireth-kdI9kYLF2ST2SRTJZatjvg==/base.apk",
        "78":3,"79":1,"81":"32","83":"2019121229","85":3,"86":"OpenGLES2",
        "87":8191,"88":int(platform),"92":15209,"93":"android",
        "94":"KqsHTwH/RGDN0MR+yzK71UI7UefpWrsmG5ee3Tj9n/77BoOFLy3WyYYAq6Av9aKZZZ6co5fPLnK3H5kNh6NZWIF1ZR6ECQoFo/zw4raRlEZLQTxu",
        "95":111207,"96":'{"cur_rate":null,"support_etc2":false}',
        "97":1,"100":str(platform),
        "102":"b'\x11]\x12FW\t\r\x05c'","104":5218,"105":1,
        "106":"https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|ac2c27398b1d5d95a4b6b6e04fa94066",
        "107":"1.7808b26c4b1c200c",
    }
    major = dict(base); major["99"] = str(platform)
    if region == "IND":
        login_data = {
            "3":str(datetime.now())[:-7],"4":"free fire","5":1,"7":str(version),
            "8":"Android OS 15 / API-35 (V1TDS35H.83-20-5-14/24971a-330658)",
            "9":"Handheld","10":"airtel","11":"WIFI","12":2400,"13":1080,"14":"400",
            "15":"ARM64 FP ASIMD AES | 2200 | 8","16":7612,
            "17":"PowerVR B-Series BXM-8-256",
            "18":"OpenGL ES 3.2 build 1.15@6133110",
            "19":device_id,"20":"152.59.31.224","21":lang_code,
            "22":str(open_id),"23":str(platform),"24":"Handheld",
            "25":"motorola moto g54 5G","26":"IND","29":str(access_token),"30":1,
            "41":"airtel","42":"WIFI",
            "57":"7428b253defc164018c604a1ebbfebdf",
            "60":114357,"61":19849,"62":639,"64":20374,"65":114357,
            "66":20374,"67":114357,"73":3,
            "74":"/data/app/~~Mr6cMT79PYUj97KuJGEBrQ==/com.garena.game.ffi-aofv3G1fCx5GFdDg47Oi8Q==/lib/arm64",
            "76":3,
            "77":"dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~Mr6cMT79PYUj97KuJGEBrQ==/com.garena.game.ffi-aofv3G1fCx5GFdDg47Oi8Q==/base.apk",
            "78":3,"79":2,"81":"64","83":"2019121269","85":3,"86":"OpenGLES2",
            "87":3071,"88":int(platform),"90":"Jabalpur","91":"MP","92":11422,
            "93":"android",
            "94":"KqsHTwQQgziZ3ASdbaca24VYSnL1s1FSwpGOcobnswClOF330XNEm0smFYu9mxXsmAn5qsy+61LhDMGQPqiWErJVyRTho7rxHMyzIRWWecvKC9ik",
            "95":111207,"96":'{"cur_rate":[60,30,90,120],"support_etc2":false}',
            "99":"0","100":str(platform),"102":{},"104":22481,"105":1,
            "106":"https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|ac2c27398b1d5d95a4b6b6e04fa94066",
            "107":"1.1686d744a88f55b9",
        }
    else:
        login_data = dict(base)
        login_data["90"]="Dhaka"; login_data["91"]="C"
        login_data["99"]="0";     login_data["103"]=1

    proto1 = encode_protobuf(major)
    proto2 = encode_protobuf(login_data)
    return encrypt_aes(proto1), encrypt_aes(proto2)

async def gen_major_login(payload, login_url, release_version):
    url = f"{login_url.rstrip('/')}/MajorLogin"
    headers = {
        "Accept":"*/*","Authorization":"Bearer ",
        "Content-Type":"application/x-www-form-urlencoded",
        "ReleaseVersion":f"{release_version}",
        "User-Agent":"UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "X-GA":"v1 1","X-GA-SV":str(int(time.time())),
        "X-Unity-Version":"2018.4.12f1",
    }
    try:
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False; ssl_ctx.verify_mode = ssl.CERT_NONE
        async with aiohttp.ClientSession() as s:
            async with s.post(url, data=payload, headers=headers, ssl=ssl_ctx,
                              timeout=aiohttp.ClientTimeout(total=15)) as r:
                if r.status != 200: return None
                content = await r.read()
                if len(content) > 64:
                    d = decode_protobuf(content[64:])
                    if d and 8 in d: return d
                d = decode_protobuf(content)
                if d: return d
    except: return None

async def gen_choose_region(region, jwt, login_url, release_version):
    url     = f"{login_url.rstrip('/')}/ChooseRegion"
    payload = encrypt_aes(create_proto({1: region.upper()}))
    headers = {
        "Accept-Encoding":"gzip","Authorization":f"Bearer {jwt}",
        "Connection":"Keep-Alive","Content-Type":"application/x-www-form-urlencoded",
        "ReleaseVersion":f"{release_version}",
        "User-Agent":"UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "X-GA":"v1 1","X-GA-SV":str(int(time.time())),
        "X-Unity-Version":"2018.4.12f1",
    }
    try:
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False; ssl_ctx.verify_mode = ssl.CERT_NONE
        async with aiohttp.ClientSession() as s:
            async with s.post(url, data=payload, headers=headers, ssl=ssl_ctx,
                              timeout=aiohttp.ClientTimeout(total=15)) as r:
                return r.status
    except Exception: return None

async def gen_get_login_data(payload, jwt, server_url, release_version):
    url = f"{server_url.rstrip('/')}/GetLoginData"
    headers = {
        "Accept":"*/*","Authorization":f"Bearer {jwt}",
        "Content-Type":"application/x-www-form-urlencoded",
        "ReleaseVersion":f"{release_version}",
        "User-Agent":"UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "X-GA":"v1 1","X-GA-SV":str(int(time.time())),
        "X-Unity-Version":"2018.4.12f1",
    }
    try:
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False; ssl_ctx.verify_mode = ssl.CERT_NONE
        async with aiohttp.ClientSession() as s:
            async with s.post(url, data=payload, headers=headers, ssl=ssl_ctx,
                              timeout=aiohttp.ClientTimeout(total=15)) as r:
                content = await r.read()
                if r.status != 200: return r.status, None
                return r.status, decode_protobuf(content)
    except: return None, None

async def create_one_account(cv, rv, lu, gop, region, region_lang, client_hint=None):
    password = gen_generate_password()
    name     = gen_generate_name()
    if client_hint is None:
        await _gen_rate_limit()

    st, uid, device, datadome = await gen_register_account(password, gop, cv, client_hint=client_hint)
    if not uid: return None, f"register(status={st})"

    tok = await gen_grant_token(uid, password, gop, cv, device, datadome)
    if not tok: return None, f"grant(uid={uid})"

    access_token = tok["access_token"]
    open_id      = tok["open_id"]
    platform     = tok.get("platform", 4)

    mr = await gen_major_register(rv, access_token, open_id, name, cv, lu, region_lang)
    if not mr or 3 not in mr: return None, f"major_reg(uid={uid})"
    account_id = mr[3]

    mlp, ldp = await gen_get_payload(access_token, open_id, platform, cv, region_lang, region)
    ml = await gen_major_login(mlp, lu, rv)
    if not ml or 8 not in ml: return None, f"login#1(uid={uid})"
    jwt_token     = ml[8]
    server_url    = ml.get(10)
    server_region = ml.get(2)

    if not server_url:
        cr_status = await gen_choose_region(region, jwt_token, lu, rv)
        if cr_status != 200: return None, f"choose_region({cr_status}, uid={uid})"
        mlp2, ldp = await gen_get_payload(access_token, open_id, platform, cv, region_lang, region)
        ml2 = await gen_major_login(mlp2, lu, rv)
        if not ml2 or 8 not in ml2: return None, f"login#2(uid={uid})"
        jwt_token     = ml2[8]
        server_url    = ml2.get(10)
        server_region = ml2.get(2)
        if not server_url: return None, f"no_server_url(uid={uid})"

    ld_status, ld = await gen_get_login_data(ldp, jwt_token, server_url, rv)
    return {
        "uid": uid, "password": password, "name": name,
        "account_id": account_id, "region": server_region,
        "nickname": ld.get(4) if ld else None,
    }, None

def save_accounts_json(accounts, path="accounts.json"):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)

async def generate_accounts(cv, rv, lu, gop, region="BD", path="accounts.json"):
    region_lang = REGION_LANG.get(region, "en")
    _register_state["lock"]        = asyncio.Lock()
    _register_state["ts"]          = 0.0
    _register_state["pause_until"] = 0.0
    lock     = asyncio.Lock()
    accounts = []
    counters = {"claimed": 0}
    save_accounts_json(accounts, path)
    ui_log("GEN", f"Generating {GEN_COUNT} accounts  ·  region {region}", Fore.MAGENTA)

    async def gen_worker():
        while True:
            async with lock:
                if counters["claimed"] >= GEN_COUNT: return
                counters["claimed"] += 1
                slot = counters["claimed"]
            while True:
                acc, e = await create_one_account(cv, rv, lu, gop, region, region_lang)
                if acc and e is None:
                    async with lock:
                        accounts.append({
                            "uid": acc["uid"], "password": acc["password"],
                            "name": acc.get("name"), "account_id": acc["account_id"],
                        })
                        save_accounts_json(accounts, path)
                        n = len(accounts)
                    print(ui_box(f"✔ ACCOUNT CREATED  {n}/{GEN_COUNT}", [
                        ("UID",        acc["uid"],                      Fore.YELLOW),
                        ("Password",   acc["password"],                 Fore.YELLOW),
                        ("Name",       acc.get("name"),                 Fore.MAGENTA),
                        ("Account ID", acc["account_id"],               Fore.GREEN),
                        ("Region",     acc.get("region") or region,     Fore.CYAN),
                    ], Fore.GREEN), flush=True)
                    break
                ui_log("FAIL", f"#{slot}  {e}  →  retry", Fore.RED, Fore.RED)

    await asyncio.gather(*[asyncio.create_task(gen_worker()) for _ in range(GEN_THREADS)])
    ui_log("GEN", f"{len(accounts)}/{GEN_COUNT} accounts saved  →  {path}", Fore.GREEN, Fore.GREEN)
    return accounts

def select_region_menu():
    os.system("cls" if os.name == "nt" else "clear")
    ui_banner()
    _REGIONS = [
        ("BD","Bangladesh"),("IND","India"),("ME","Middle East"),
        ("ID","Indonesia"),("VN","Vietnam"),("TH","Thailand"),
        ("PK","Pakistan"),("TW","Taiwan"),("RU","Russia"),
        ("SAC","South America"),("BR","Brazil"),("NA","North America"),
        ("SG","Singapore"),("US","United States"),
    ]
    while True:
        print()
        print(f"{B}{Fore.CYAN}╭─ SELECT REGION {'─' * (UI_W - 16)}{RST}")
        for i, (code, name) in enumerate(_REGIONS, 1):
            print(f"{B}{Fore.CYAN}│{RST}  {B}{Fore.GREEN}[{i}]{RST} {B}{Fore.WHITE}{name} {Fore.YELLOW}({code}){RST}")
        exit_n = len(_REGIONS) + 1
        print(f"{B}{Fore.CYAN}│{RST}  {B}{Fore.RED}[{exit_n}]{RST} {B}{Fore.WHITE}Exit{RST}")
        print(f"{B}{Fore.CYAN}╰{'─' * (UI_W - 1)}{RST}")
        c = ui_input("Choose option")
        if c.isdigit():
            idx = int(c)
            if 1 <= idx <= len(_REGIONS): return _REGIONS[idx - 1][0]
            if idx == exit_n:             return None
        print(f"{B}{Fore.RED}  ✖ Invalid option, enter 1–{exit_n}{RST}")

def ask_clan_id():
    print()
    print(f"{B}{Fore.CYAN}╭─ CLAN {'─' * (UI_W - 8)}{RST}")
    print(f"{B}{Fore.CYAN}│{RST}  {B}{Fore.WHITE}Bots will request to join this clan{RST}")
    print(f"{B}{Fore.CYAN}╰{'─' * (UI_W - 1)}{RST}")
    while True:
        v = ui_input("Enter Clan ID")
        if v.isdigit():
            print(f"{B}{Fore.GREEN}  ✔ Clan ID set: {Fore.YELLOW}{v}{RST}\n")
            return int(v)
        print(f"{B}{Fore.RED}  ✖ Clan ID must be numbers only{RST}")

version_url = 'https://version.common.redflamenco.com'
aes_key = bytes.fromhex("5967267463254445756836255a635e38")
aes_iv  = bytes.fromhex("366f795a4472323245337963686a4d25")
bio_text = "[B][C][00FF00]GG msg @chhetri_exe"
default_emote_id = 909000001

admin_uids = [3074306062, 5853144564]
accept_all_team_invite = True
auto_accept_friend = True
target_clan_id = int(os.environ.get("FF_BOT_CLAN", "3107973860") or "3107973860")

game_version = None 
release_version = None 
login_url = None 
gop_url_1 = None 
gop_url_2 = None 
vercfg_sign = None 
field_106 = None 
access_token = None 
open_id = None 
platform = None 
account_id = None
region = None
jwt_token = None
server_url = None
timestamp = None
key = None
iv = None
stronghold_raw = None
nickname = None
chat_server = None
online_server = None
clan_id = None
clan_key = None
level = None
exp = None

chat_writer = None
online_writer = None

match_tasks = set()

def _spawn_match(json_data, account_id, region, game_version, stronghold_raw):
    t = asyncio.create_task(
        process_game_udp(json_data, account_id, region, game_version, stronghold_raw)
    )
    match_tasks.add(t)               # GC হয়ে task মরা আটকাবে
    t.add_done_callback(match_tasks.discard)
    return t

async def _wait_all(events, timeout):
    try:
        await asyncio.wait_for(
            asyncio.gather(*[e.wait() for e in events]), timeout=timeout
        )
        return True
    except asyncio.TimeoutError:
        return False

CMD_PLAYER_JOIN    = 101
CMD_SAFE_ZONE      = 117
CMD_DEAD           = 107
CMD_KNOCK_DOWN     = 139
CMD_PENDING_REVIVE = 256
CMD_REVIVE         = 393
CMD_GRI_SYNC       = 1901
CMD_SYNC_TIME      = 2000
CMD_MY_STATE       = 2001
CMD_OTHER_STATES   = 2012
CMD_PLAYER_STATE_SYNC_WAITINGPHASE = 2038

SENDOPTION_NONE     = 0
SENDOPTION_RELIABLE = 2
FLAG_ENCRYPTED      = 1

SEND_HZ          = 10.0
MOVE_INTERVAL    = 1.0 / SEND_HZ
MOVE_STEP        = 515.0
SERVER_TICK_HZ   = 30.0
MOVE_ARRIVE_DIST = 150.0
MOVE_CLIMB_RATE  = 0.35
MOVE_DODGE       = 500.0
MOVE_TURN_DEG    = 120.0
TARGET_STALE     = 3.0
TARGET_COAST     = 3.0

PHASE_NAMES    = {1: "PREPARE", 2: "phase2", 3: "FIGHT", 4: "phase4", 5: "ROUND_END"}

ZONE_RADIUS_SCALE    = 1000.0
ZONE_DANGER_FRACTION = 0.75
RESYNC_DIST          = 120000.0
BLOCK_DIST           = 1500.0
BLOCK_TICKS          = 5
SLIDE_HOLD           = 1.5
MOVE_DEFAULT_POS     = (128749, 15456, 590657)
MOVE_PATROL_RADIUS   = 3500.0

movement_type          = "auto"
follow_distance        = 250.0
SPIN_DEG_NORMAL        = 90.0
SPIN_DEG_ENEMY         = 144.0
ZONE_ORBIT_RADIUS      = 1200.0
TEAMMATE_NEAR_DIST     = 1000.0
PLAYER_SWITCH_INTERVAL = 4.0

# BR Rank chances: 20% zone, 60% teammates, 20% enemies
CHANCE_TEAMMATE_BR     = 60.0
CHANCE_ENEMY_BR        = 20.0
CHANCE_ZONE_BR         = 20.0

DEFAULT_SPAWN_POS = {
    8:  (128749, 15456, 590657),
}

def get_default_pos(ms):
    gmode = ms.get("game_mode", 8) if isinstance(ms, dict) else 8
    return DEFAULT_SPAWN_POS.get(gmode, MOVE_DEFAULT_POS)

MOVE_HZ = SEND_HZ
DASH_VEL = 500
STEP_PER_TICK = MOVE_STEP
STICK_DIST = MOVE_ARRIVE_DIST
CHASE_Y_LERP = MOVE_CLIMB_RATE
CMD_PLAYER_STATE_UPLOAD = CMD_MY_STATE


def _zag(v):
    return (v >> 1) ^ -(v & 1)

def parse_player_join(body):
    if body is None or len(body) < 4:
        return None
    try:
        p = 0
        user_id, p = _rd_varint(body, p)
        _samo_id, p = _rd_varint(body, p)
        player_id, p = _rd_varint(body, p)
        raw_len, p = _rd_varint(body, p)
        n = _zag(raw_len)
        if n < 0 or p + n > len(body):
            name = ""
        else:
            name = body[p:p + n].decode("utf-8", "replace")
    except (IndexError, ValueError):
        return None
    return user_id, player_id, name

def decode_server_time(body):
    if body is None or len(body) < 1:
        return None
    try:
        tick, p = _rd_varint(body, 0)
        phase = body[p] if p < len(body) else 0
    except (IndexError, ValueError):
        return None
    return tick, phase

def get_match_phase(body):
    if body is None or len(body) < 2:
        return None
    try:
        block_len = struct.unpack_from("<H", body, 0)[0]
        p = 2
        end = min(2 + block_len, len(body))
        fields = {}
        while p < end:
            fid = body[p]; p += 1
            if p >= end: break
            val, p = _rd_varint(body, p)
            fields[fid] = val
        if 3 not in fields:
            return None
        val = fields[3]
        if val < 0x10000:
            return None
        phase = (val >> 16) & 0xFFFF
        start = (val >> 32) & 0xFFFFFFFF
        end_t = val & 0xFFFF
        return phase, fields.get(2), start, end_t
    except Exception:
        return None

def decode_safezone(body):
    try:
        p = 0
        stage = body[p]; p += 1
        x, p = _rd_varint(body, p); z, p = _rd_varint(body, p)
        outer_center = (_zag(x), _zag(z))
        outer_radius, p = _rd_varint(body, p)
        x, p = _rd_varint(body, p); z, p = _rd_varint(body, p)
        inner_center = (_zag(x), _zag(z))
        inner_radius, p = _rd_varint(body, p)
        return {"stage": stage,
                "outer_center": outer_center, "outer_radius": outer_radius,
                "inner_center": inner_center, "inner_radius": inner_radius}
    except Exception:
        return None

def decode_players_v2(body):
    players = {}
    if not body or len(body) < 4:
        return players
    p = 2
    while p < len(body) - 1:
        try:
            sid = body[p]; p += 1
            x, p = _rd_varint(body, p); y, p = _rd_varint(body, p); z, p = _rd_varint(body, p)
            vx, p = _rd_varint(body, p); vy, p = _rd_varint(body, p); vz, p = _rd_varint(body, p)
            yrot = body[p]; p += 1
            ay = body[p]; p += 1; axz = body[p]; p += 1
            ps = body[p]; p += 1; pp = body[p]; p += 1
            plat, p = _rd_varint(body, p)
            cust = body[p]; p += 1
        except (IndexError, ValueError):
            break
        pos = (_zag(x), _zag(y), _zag(z))
        if not (1 <= sid <= 64) or any(abs(v) > 4000000 for v in pos):
            break
        players[sid] = {"pos": pos, "vel": (_zag(vx), _zag(vy), _zag(vz)),
                        "yrot": yrot, "aim_y": ay, "aim_xz": axz,
                        "physx_state": ps, "physx_pose": pp,
                        "platform": plat, "custom": cust}
    return players

def move_mode():
    m = str(movement_type).strip().lower()
    if m in ("follow_enemie", "follow_enemy"):
        return "follow_enemie"
    if m in ("zone_center", "follow_teammate"):
        return m
    return "auto"

def move_new_state(acc_id, mode_name="BR_RANK", host_uid=None, guest_id=None, game_mode=8):
    gmode = int(game_mode) if game_mode else 8
    init_pos = DEFAULT_SPAWN_POS.get(gmode, MOVE_DEFAULT_POS)
    return {
        "account_id": int(acc_id) if acc_id else 0,
        "guest_id": int(guest_id) if guest_id else None,
        "host_uid": int(host_uid) if host_uid else None,
        "game_mode": gmode,
        "my_id": None, "my_short": None, "my_pos": None, "server_pos": None,
        "anchor_pos": init_pos,
        "blocked_ticks": 0,
        "roster": {},
        "players": {},
        "target": None,
        "target_mode": "zone_center",
        "target_switch_time": 0.0,
        "next_decision_time": 0.0,
        "zone_center": None, "zone_radius": 0.0,
        "phase": None, "round_no": None,
        "alive": True,
        "server_tick": None, "tick_local": None, "tick_rate": 30.0,
        "joined_at": None,
        "yaw": 0.0,
        "slide_sign": 1.0, "slide_until": 0.0, "dodge_tries": 1,
        "errors": 0, "warned_join": False, "pos_known": False,
        "ticks": 0,
        "mode_name": mode_name,
        "start_time": time.time(),
    }

def move_on_join(ms, body, now):
    info = parse_player_join(body)
    if info is None:
        return
    uid, full_id, name = info
    clean_name = "".join(c for c in name if c.isprintable()).strip() or name.strip() or "Player"
    short_id = full_id & 0xFF
    ms["roster"][short_id] = (full_id, clean_name, uid)
    is_me = False
    acc = ms.get("account_id")
    gid = ms.get("guest_id")
    if acc:
        try:
            acc_int = int(acc)
            uid_int = int(uid)
            if uid_int == acc_int or _zag(uid_int) == acc_int:
                is_me = True
        except Exception:
            pass
    if gid and not is_me:
        try:
            gid_int = int(gid)
            uid_int = int(uid)
            if uid_int == gid_int or _zag(uid_int) == gid_int:
                is_me = True
        except Exception:
            pass
    if is_me or (ms.get("my_short") is not None and short_id == ms["my_short"]):
        ms["my_id"]    = full_id
        ms["my_short"] = short_id
        ms["my_team"]  = (full_id >> 24) & 0xFF
        if ms["joined_at"] is None:
            ms["joined_at"] = now
        print(f"[{ms.get('mode_name','GAME')}] [MOVE] Joined: short={short_id} id=0x{full_id:08X} name={clean_name}", flush=True)
    else:
        is_mate = move_is_teammate(ms, short_id)
        role = "Teammate" if is_mate else "Enemy"
        print(f"[{ms.get('mode_name','GAME')}] [MOVE] Player: short={short_id} name={clean_name} ({role})", flush=True)

def move_on_down(ms, body):
    if not body:
        return
    pid, _ = _rd_varint(body, 0)
    if ms["my_id"] is not None and pid == ms["my_id"] and ms["alive"]:
        ms["alive"] = False
        print(f"[{ms.get('mode_name','GAME')}] [MOVE] We are down", flush=True)

def move_on_revive(ms, body):
    if not body:
        return
    pid, _ = _rd_varint(body, 0)
    if ms["my_id"] is not None and pid == ms["my_id"] and not ms["alive"]:
        ms["alive"] = True
        print(f"[{ms.get('mode_name','GAME')}] [MOVE] Revived", flush=True)

def move_on_gri(ms, body):
    parsed = get_match_phase(body)
    if parsed is None:
        return
    phase, round_no, _start, _end = parsed
    ms["phase"] = phase
    if round_no is not None:
        ms["round_no"] = round_no
    print(f"[{ms.get('mode_name','GAME')}] [MOVE] Phase: {PHASE_NAMES.get(phase, 'phase%d' % phase)}", flush=True)

def move_on_safe_zone(ms, body):
    zone = decode_safezone(body)
    if zone is None:
        return
    center = zone.get("inner_center") or zone.get("outer_center")
    radius = zone.get("inner_radius") or zone.get("outer_radius") or 0
    if not center or radius <= 0:
        return
    ms["zone_center"] = center
    ms["zone_radius"] = radius * ZONE_RADIUS_SCALE

def move_on_server_time(ms, body, now, send=None):
    parsed = decode_server_time(body)
    if parsed is None:
        return
    tick = parsed[0]
    if ms["server_tick"] is not None and ms["tick_local"] is not None:
        dt    = now - ms["tick_local"]
        dtick = tick - ms["server_tick"]
        if dt > 0.5 and 0 < dtick < 10000:
            ms["tick_rate"] = ms["tick_rate"] * 0.7 + (dtick / dt) * 0.3
    ms["server_tick"] = tick
    ms["tick_local"]  = now
    if send:
        send(CMD_SYNC_TIME, SENDOPTION_NONE, 0, 1, _build_sync_time_ack(tick))

def move_seed_my_pos(ms, pos):
    ms["server_pos"] = pos
    if ms.get("anchor_pos") is None:
        ms["anchor_pos"] = pos
    mine = ms["my_pos"]
    if mine is None or not ms["pos_known"]:
        ms["my_pos"] = pos
        ms["pos_known"] = True
        ms["blocked_ticks"] = 0
        return
    gap = math.hypot(pos[0] - mine[0], pos[2] - mine[2])
    if gap > RESYNC_DIST:
        ms["my_pos"] = pos
        ms["blocked_ticks"] = 0
    elif gap > BLOCK_DIST:
        ms["blocked_ticks"] += 1
        if ms["blocked_ticks"] >= BLOCK_TICKS:
            ms["my_pos"] = pos
    else:
        ms["blocked_ticks"] = 0

def move_on_my_state(ms, body):
    if not body or len(body) < 4:
        return
    try:
        p = 0
        _mt, p = _rd_varint(body, p)
        _cnt, p = _rd_varint(body, p)
        short_id, p = _rd_varint(body, p)
        x, p = _rd_varint(body, p)
        y, p = _rd_varint(body, p)
        z, p = _rd_varint(body, p)
        pos = (_zag(x), _zag(y), _zag(z))
        if not (1 <= short_id <= 64):
            return
        # CMD_MY_STATE সবসময় এই account এর নিজের state — short যাই হোক accept করো
        if ms.get("my_short") is None:
            ms["my_short"] = short_id
            if ms.get("my_id") is None:
                team = ms.get("my_team") or 1
                ms["my_id"] = (team << 24) | short_id
            if short_id in ms.get("roster", {}):
                full_id = ms["roster"][short_id][0]
                ms["my_id"] = full_id
                ms["my_team"] = (full_id >> 24) & 0xFF
            print(f"[{ms.get('mode_name','GAME')}] [MOVE] my_short set from CMD_MY_STATE: short={short_id}", flush=True)
        elif ms["my_short"] != short_id:
            # server দিল অন্য short — update করো
            ms["my_short"] = short_id
            if short_id in ms.get("roster", {}):
                full_id = ms["roster"][short_id][0]
                ms["my_id"] = full_id
                ms["my_team"] = (full_id >> 24) & 0xFF
        move_seed_my_pos(ms, pos)
    except Exception:
        pass

def move_on_waiting_phase(ms, body, now):
    players = decode_players_v2(body)
    if not players:
        return
    if ms.get("my_short") is not None and ms["my_short"] in players:
        move_seed_my_pos(ms, players[ms["my_short"]]["pos"])
    for short, info in players.items():
        if ms.get("my_short") is not None and short == ms["my_short"]:
            continue
        prev = ms["players"].get(short)
        vel  = prev["vel"] if prev else (0.0, 0.0)
        if prev:
            dt = now - prev["seen"]
            if 0.01 < dt < 2.0:
                vx = (info["pos"][0] - prev["pos"][0]) / dt
                vz = (info["pos"][2] - prev["pos"][2]) / dt
                if abs(vx) < 30000 and abs(vz) < 30000:
                    vel = (vx, vz)
        ms["players"][short] = {"pos": info["pos"], "vel": vel, "seen": now,
                                "pose": info.get("physx_pose", 0)}

def move_on_other_states(ms, body, now):
    players = decode_players_v2(body)
    if not players:
        return
    if ms.get("my_short") is not None and ms["my_short"] in players:
        move_seed_my_pos(ms, players[ms["my_short"]]["pos"])
    for short, info in players.items():
        if ms.get("my_short") is not None and short == ms["my_short"]:
            continue
        prev = ms["players"].get(short)
        vel  = prev["vel"] if prev else (0.0, 0.0)
        if prev:
            dt = now - prev["seen"]
            if 0.01 < dt < 2.0:
                vx = (info["pos"][0] - prev["pos"][0]) / dt
                vz = (info["pos"][2] - prev["pos"][2]) / dt
                if abs(vx) < 30000 and abs(vz) < 30000:
                    vel = (vx, vz)
        ms["players"][short] = {"pos": info["pos"], "vel": vel, "seen": now,
                                "pose": info.get("physx_pose", 0)}

def move_dispatch(ms, cmd, body, now, send=None):
    try:
        if cmd == CMD_PLAYER_JOIN:
            move_on_join(ms, body, now)
        elif cmd in (CMD_DEAD, CMD_KNOCK_DOWN, CMD_PENDING_REVIVE):
            move_on_down(ms, body)
        elif cmd == CMD_REVIVE:
            move_on_revive(ms, body)
        elif cmd == CMD_GRI_SYNC:
            move_on_gri(ms, body)
        elif cmd == CMD_SAFE_ZONE:
            move_on_safe_zone(ms, body)
        elif cmd == CMD_SYNC_TIME:
            move_on_server_time(ms, body, now, send)
        elif cmd == CMD_MY_STATE:
            move_on_my_state(ms, body)
        elif cmd == CMD_PLAYER_STATE_SYNC_WAITINGPHASE:
            move_on_waiting_phase(ms, body, now)
        elif cmd == CMD_OTHER_STATES:
            move_on_other_states(ms, body, now)
    except Exception as e:
        ms["errors"] = ms.get("errors", 0) + 1
        if ms["errors"] <= 10:
            print(f"[MOVE] handler cmd={cmd} error: {e}", flush=True)

def move_is_teammate(ms, short):
    if ms.get("my_short") is not None and short == ms["my_short"]:
        return False
    entry = ms["roster"].get(short)
    if entry is None:
        return False
    full_id = entry[0]
    p_uid = entry[2] if len(entry) > 2 else None
    if ms.get("host_uid") is not None and (p_uid == ms["host_uid"] or full_id == ms["host_uid"]):
        return True
    if ms.get("my_id") is not None:
        return ((full_id >> 24) & 0xFF) == ((ms["my_id"] >> 24) & 0xFF)
    return ((full_id >> 24) & 0xFF) == 1

def move_nearest_enemy(ms):
    my = ms.get("my_pos")
    if not my or not ms.get("players"):
        return None, float("inf")
    nearest = None
    min_d = float("inf")
    for short, p in ms["players"].items():
        if move_is_teammate(ms, short):
            continue
        d = math.hypot(p["pos"][0] - my[0], p["pos"][2] - my[2])
        if d < min_d:
            min_d = d
            nearest = (short, p, d)
    return nearest, min_d

def move_is_near_enemy(ms, threshold=5000.0):
    _near, d = move_nearest_enemy(ms)
    return d <= threshold

def move_get_teammates(ms, now):
    my = ms.get("my_pos")
    if not my or not ms.get("players"):
        return {}
    mates = {}
    for short, p in ms["players"].items():
        if short == ms.get("my_short") or now - p["seen"] > TARGET_STALE:
            continue
        if move_is_teammate(ms, short):
            d = math.hypot(p["pos"][0] - my[0], p["pos"][2] - my[2])
            mates[short] = (p, d)
    return mates

def move_get_enemies(ms, now):
    my = ms.get("my_pos")
    if not my or not ms.get("players"):
        return {}
    enemies = {}
    for short, p in ms["players"].items():
        if short == ms.get("my_short") or now - p["seen"] > TARGET_STALE:
            continue
        if not move_is_teammate(ms, short):
            d = math.hypot(p["pos"][0] - my[0], p["pos"][2] - my[2])
            enemies[short] = (p, d)
    return enemies

def move_zone_orbit_point(ms, my, now):
    c = ms.get("zone_center")
    if c is not None and ms.get("zone_radius", 0) > 0:
        cx, cz = c[0], c[-1]
        cy = my[1]
        orbit_r = ZONE_ORBIT_RADIUS
    else:
        anchor = ms.get("anchor_pos") or my
        cx, cy, cz = anchor[0], my[1], anchor[2]
        orbit_r = ZONE_ORBIT_RADIUS
    dx = my[0] - cx
    dz = my[2] - cz
    dist = math.hypot(dx, dz)
    if dist > (orbit_r + 200.0):
        return (int(cx), cy, int(cz)), 0.0
    current_angle = math.atan2(dz, dx) if dist > 1.0 else 0.0
    next_angle = current_angle + 0.45
    target_x = int(cx + orbit_r * math.cos(next_angle))
    target_z = int(cz + orbit_r * math.sin(next_angle))
    return (target_x, cy, target_z), 0.0

def move_update_decision(ms, now):
    my = ms.get("my_pos") or get_default_pos(ms)
    mates = move_get_teammates(ms, now)
    enemies = move_get_enemies(ms, now)
    cur_target = ms.get("target")
    cur_mode = ms.get("target_mode")
    time_on_target = now - ms.get("target_switch_time", 0.0)
    decision_due = now >= ms.get("next_decision_time", 0.0)
    near_mates = {s: item for s, item in mates.items() if item[1] <= TEAMMATE_NEAR_DIST}
    if near_mates:
        if cur_mode == "follow_teammate_near" and cur_target in near_mates and time_on_target < PLAYER_SWITCH_INTERVAL:
            return
        candidates = list(near_mates.keys())
        if len(candidates) > 1 and cur_target in candidates:
            candidates.remove(cur_target)
        chosen = min(candidates, key=lambda s: near_mates[s][1]) if candidates else cur_target
        ms["target"] = chosen
        ms["target_mode"] = "follow_teammate_near"
        ms["target_switch_time"] = now
        ms["next_decision_time"] = now + PLAYER_SWITCH_INTERVAL
        return
    if not decision_due and time_on_target < PLAYER_SWITCH_INTERVAL:
        if cur_mode in ("zone_center", "follow_enemie", "follow_teammate"):
            return
    if not mates and enemies:
        roll_mode = "follow_enemie"
    else:
        total_p = CHANCE_TEAMMATE_BR + CHANCE_ENEMY_BR + CHANCE_ZONE_BR
        roll = random.uniform(0.0, total_p)
        if roll < CHANCE_TEAMMATE_BR:
            roll_mode = "follow_teammate"
        elif roll < (CHANCE_TEAMMATE_BR + CHANCE_ENEMY_BR):
            roll_mode = "follow_enemie"
        else:
            roll_mode = "zone_center"
    if roll_mode == "follow_teammate" and mates:
        candidates = list(mates.keys())
        if len(candidates) > 1 and cur_target in candidates:
            candidates.remove(cur_target)
        chosen = min(candidates, key=lambda s: mates[s][1]) if candidates else cur_target
        ms["target"] = chosen
        ms["target_mode"] = "follow_teammate"
    elif (roll_mode == "follow_enemie" or not mates) and enemies:
        candidates = list(enemies.keys())
        if len(candidates) > 1 and cur_target in candidates:
            candidates.remove(cur_target)
        chosen = min(candidates, key=lambda s: enemies[s][1]) if candidates else cur_target
        ms["target"] = chosen
        ms["target_mode"] = "follow_enemie"
    else:
        ms["target"] = None
        ms["target_mode"] = "zone_center"
    ms["target_switch_time"] = now
    ms["next_decision_time"] = now + PLAYER_SWITCH_INTERVAL

def move_pick_target(ms, now, mode):
    my = ms["my_pos"]
    cands = {}
    for short, p in ms["players"].items():
        if short == ms["my_short"] or now - p["seen"] > TARGET_STALE:
            continue
        mate = move_is_teammate(ms, short)
        if mode == "follow_teammate" and not mate:
            continue
        if mode == "follow_enemie" and mate:
            continue
        cands[short] = math.hypot(p["pos"][0] - my[0], p["pos"][2] - my[2])
    if not cands:
        chosen = None
    elif ms["target"] in cands:
        chosen = ms["target"]
    else:
        chosen = min(cands, key=cands.get)
    ms["target"] = chosen
    return chosen

def move_target_pos(p, now):
    gap = now - p["seen"]
    if gap <= 0.05 or gap > TARGET_COAST:
        return p["pos"]
    vx, vz = p["vel"]
    return (p["pos"][0] + vx * gap, p["pos"][1], p["pos"][2] + vz * gap)

def move_aim_point(ms, now):
    mode_cfg = move_mode()
    my = ms.get("my_pos") or get_default_pos(ms)
    if mode_cfg == "auto":
        move_update_decision(ms, now)
        mode = ms.get("target_mode", "zone_center")
        target = ms.get("target")
        if mode in ("br_follow_near", "follow_teammate_near") and target in ms.get("players", {}):
            p = ms["players"][target]
            return move_target_pos(p, now), float(follow_distance)
        if mode == "follow_teammate" and target in ms.get("players", {}):
            p = ms["players"][target]
            return move_target_pos(p, now), float(follow_distance)
        if mode == "follow_enemie" and target in ms.get("players", {}):
            p = ms["players"][target]
            return move_target_pos(p, now), 350.0
        return move_zone_orbit_point(ms, my, now)
    elif mode_cfg != "zone_center":
        short = move_pick_target(ms, now, mode_cfg)
        if short is not None:
            return move_target_pos(ms["players"][short], now), float(follow_distance)
    return move_zone_orbit_point(ms, my, now)

def move_patrol_point(ms, my, now):
    anchor = ms.get("anchor_pos") or my
    rad = math.radians((now * 60.0) % 360.0)
    return (anchor[0] + MOVE_PATROL_RADIUS * math.cos(rad), my[1],
            anchor[2] + MOVE_PATROL_RADIUS * math.sin(rad))

def move_pid(ms):
    if ms.get("my_id") is not None:
        return ms["my_id"]
    if ms.get("my_short") is not None:
        team = ms.get("my_team") or 1
        return (team << 24) | ms["my_short"]
    acc = ms.get("account_id", 0)
    return (acc & 0xFFFF) | 0x01000000

def move_plan(ms, now):
    my = ms["my_pos"]
    if my is None:
        my = get_default_pos(ms)
        ms["my_pos"] = my
    aim = move_aim_point(ms, now)
    if aim is None:
        point, stop_dist = move_patrol_point(ms, my, now), 0.0
    else:
        point, stop_dist = aim
    dx = point[0] - my[0]
    dz = point[2] - my[2]
    dist = math.hypot(dx, dz)
    new_y = int(my[1] + (point[1] - my[1]) * MOVE_CLIMB_RATE)
    if dist <= stop_dist or dist < 1e-6:
        return (my[0], new_y, my[2]), dist, False
    if ms["blocked_ticks"] >= BLOCK_TICKS:
        if now > ms["slide_until"]:
            ms["slide_sign"]  = -ms["slide_sign"]
            ms["slide_until"] = now + SLIDE_HOLD
            ms["dodge_tries"] = min(ms["dodge_tries"] + 1, 6)
        reach = MOVE_DODGE * ms["dodge_tries"]
        ux, uz = dx / dist, dz / dist
        px, pz = -uz * ms["slide_sign"], ux * ms["slide_sign"]
        return (int(my[0] + px * reach), new_y, int(my[2] + pz * reach)), dist, True
    ms["dodge_tries"] = 1
    step = MOVE_STEP if dist > MOVE_STEP else dist
    nx = my[0] + dx / dist * step
    nz = my[2] + dz / dist * step
    return (int(nx), new_y, int(nz)), dist, True

def move_server_time(ms, now):
    if ms["server_tick"] is None:
        if ms["joined_at"] is None:
            return 0
        return int((now - ms["joined_at"]) * 1000.0) & 0xFFFFFFFF
    elapsed = now - ms["tick_local"]
    ticks = ms["server_tick"] + elapsed * ms["tick_rate"]
    return int(ticks * 1000.0 / ms["tick_rate"]) & 0xFFFFFFFF

def move_next_yaw(ms):
    near = move_is_near_enemy(ms, threshold=5000.0)
    spin_step = SPIN_DEG_ENEMY if near else SPIN_DEG_NORMAL
    ms["yaw"] = (ms.get("yaw", 0.0) + spin_step) % 360.0
    return ms["yaw"]

async def move_send_position_async(ms, old_pos, new_pos, yaw, now, sock, addr, udp_key, order, loop):
    dx = new_pos[0] - old_pos[0]
    dz = new_pos[2] - old_pos[2]
    d  = math.hypot(dx, dz)
    rad = math.radians(yaw)
    fx, fz = math.sin(rad), math.cos(rad)
    if d >= 1:
        ux, uz = dx / d, dz / d
        vel  = (int(ux * 500), 0, int(uz * 500))
        tdir = (int(ux * 100), int(uz * 100))
        pose = 7
    else:
        vel  = (0, 0, 0)
        tdir = (int(fx * 100), int(fz * 100))
        pose = 4
    body = build_player_state_2001(
        pid   = move_pid(ms),
        pos   = new_pos,
        rot   = (0, 0, 100),
        tdir  = tdir,
        vel   = vel,
        aim   = (fx, 0.0, fz),
        st    = move_server_time(ms, now),
        pose  = pose,
        ping  = 1000,
    )
    pkt = encode_udp(2001, 0, 0, 0, body, udp_key, order)
    try:
        await loop.sock_sendall(sock, pkt)
    except Exception as e:
        print(f"[UDP:{ms.get('account_id','?')}] move send error: {e}", flush=True)


def _f2v(f):
    return struct.unpack("<I", struct.pack("<f", float(f)))[0]


def build_player_state_2001(pid, pos, rot, tdir, vel, aim, st, state=0, pose=0, plat=0, ping=1000):
    o = bytearray()
    _put_varint(o, pid)
    _put_zig(o, pos[0]); _put_zig(o, pos[1]); _put_zig(o, pos[2])
    _put_zig(o, rot[0]); _put_zig(o, rot[1]); _put_zig(o, rot[2])
    _put_zig(o, tdir[0]); _put_zig(o, tdir[1])
    _put_zig(o, vel[0]); _put_zig(o, vel[1]); _put_zig(o, vel[2])
    o.append(state & 0xFF)
    o.append(pose & 0xFF)
    _put_varint(o, _f2v(aim[0])); _put_varint(o, _f2v(aim[1])); _put_varint(o, _f2v(aim[2]))
    _put_varint(o, plat)
    o.append(0); _put_varint(o, ping); o.append(0); _put_varint(o, 0); o.append(0)
    _put_varint(o, int(st) & 0xFFFFFFFF)
    return bytes(o)


def exit_game(key, iv):
    fields = {
        1: 3
    }

    return create_packet(encode_protobuf(fields), '0324', key, iv)


def invite_player_in_team(target_uid, key, iv):
    fields = {
        1: 2,
        2: {
            1: int(target_uid),
            2: "BD",
            4: 1
        }
    }

    return create_packet(encode_protobuf(fields), '0524', key, iv)


def create_team_br_rank(region, game_version, key, iv):
    fields = {
        "1": 1,
        "2": {
            "2": "b'\\x01'",
            "3": 1,
            "4": 3,
            "5": "en",
            "8": [
                {
                    "1": "IDC1",
                    "2": 221,
                    "3": str(region)
                },
                {
                    "1": "IDC2",
                    "2": 231,
                    "3": str(region)
                },
                {
                    "1": "IDC3",
                    "2": 272,
                    "3": str(region)
                }
            ],
            "9": 2,
            "10": "b\"\\x01\\t\\n\\x0b\\x12\\x19 ')\"",
            "11": 1,
            "13": 1,
            "14": {
                "1": "088B823F7EAE48D802010100000000010014000200110002CAD64C0713F8F907467625141100000138e848dc0e748c3f6aa04d81000000ff00000100cacfa16d",
                "2": 39,
                "3": "b'\\x7fX[P\\x11\\x00\\x06N\\x07QQ\\x0c\\x01\\x05\\x06Q\\x06PQ\\x0c\\t\\n\\x0c\\x04\\x01\\r\\x05\\x00\\x01\\x0b\\x00\\x05\\x02\\r\\x04T\\x01V\\x02S\\x11\\x04\\x01O|\\\\GAK\\x19\\x06\\x1e\\x04\\x19\\x10\\x08\\x03K\\x05T\\x7ft\\x01ZhBc~}gKGtd[yw\\x0fw\\x0f`y\\x03\\x7f\\x7f\\x08\\x13\\x02E{ZgSwU\\x7fO\\x7fg~vQTvwOY{Q\\\\[[VTaF\\x0b\\x11S_]M\\x1ed}\\x1fvFB\\x04LdkfG\\x05AESHYEd\\x12K\\x7fME\\x08o}}[Fk\\x1eA\\r\\x0f\\x12\\x07\\x01IZrM`bEVrL^oU_\\tzcA\\x19\\x07cyAjAwvn\\x08\\x11\\tJF\\x02`\\x1cRbe\\x1ah\\x08rAoZ@RC~^K\\x1ax\\x19ZH@x\\x0c\\x14\\x07NuwPqZKAS|Y\\x1d\\x08Dsb\\x03~N@OrXVQ\\x05`}\\x0e\\x1a\\x08K\\x02XdCTFIg{B}sUi\\x00CD|`oCzm~P|g\\x08\\x13\\x02\\x01M\\x7fOx{Ee\\x05U\\x0b\\x01Y\\x05}HWp_Adj`BQd`]\\x06\\x0f\\x16\\x03Oq\\x1a\\x06Qab\\x07vC\\x1b\\x01_\\x05_c\\x07PC\\x19Z\\x03t\\x12w\\x1cb\\x02\\x0c\\x15\\x06IVJ~P@\\x7fkp\\x07cl\\x05Ahhq\\x00aEU\\x1dFJ\\x04~tr\\x08\\x11\\x03\\x06NDw\\x05\\x12P^G|Vz@^egKCB\\x04\\x05Ix\\x01@Y|Np\\n\\x16\\x07MYDFY{__\\\\t@SC_\\x1edtQAT\\x7fcF\\x19\\x0bajD\\x04'",
                "4": "{_]\\",
                "6": 12,
                "7": "b'\\x11db\\x02vaR\\x17\\x1d'",
                "8": str(game_version),
                "9": 3,
                "10": 1,
                "11": "b'\\x03bbSQ6zr1M2nBAtV2KyoVlcl7h0wG5Vf4Veb7Rdr3M42aCJ90Mf9yOnfgp3Q4dkH2h+SWYceZIWBvTsewdYHLs4/BQTLjbak2/7+9XX1hsJJrxVh1ABET+TN6q12DU7mX2DJ9ZbLH8UUfF6w1zqg255EseDe1wzjDM6Vt4mPthYmBRaLD4i1yySLB1osdH2jj5cktEt9O0f6Qpn0GqtrwVi8hMBGyzSxYWO1HAVeSnCQY2SzQ11RIxfmJ0wHhrq05uKhgr/fqIQbWKuNTctx15nAI8wBc+CZnwRg1ZBbGOfBEJCGEt/5DVSJ8i/4TG+2hDbYGgx38ICraQWHGSGcTJKr8/nf27u5kDM50jNRknSbqHkU4NFYgHL8dkAApKucL7+lvGRsdYhnD37tcvevANGxnnmg19Ql35mP2RYU9xGlbJm2w03FlCL/6m3tE3JOi6x6R4FONskAh346zsNMiohR4Dy1hslClH5Dn6PyEwoLeiW6INNQAYxcV0EWA7tTq2Fj7SwA2XUbziijxbsZ6AcWW8tar00z5+hVHEaEljDXA9c3XHWTdKAAIBLJPxigT0tm6o5UvLa4Vi29V5vE3rg7WHnXfBq26lNnMnEVuklaxerxZyu/tmQWen7Qzp+h2YHKTdRMn++Yz3slGAM4OGnU56ELtMnJT6FdqP6PNQb2dIJ5HwylS00T45LTvCA19/QzEJFo='"
            },
            "19": 329,
            "21": "b'7OR\\x19U'",
            "24": [
                {
                    "1": 3,
                    "2": 394
                },
                {
                    "1": 4,
                    "2": 391
                },
                {
                    "1": 5,
                    "2": 192
                },
                {
                    "1": 29,
                    "2": 204
                },
                {
                    "1": 22,
                    "2": 120
                },
                {
                    "1": 14,
                    "2": 175
                },
                "b'\\x08\\x15'"
            ],
            "27": "a_6534489873065906362"
        }
    }

    return create_packet(encode_protobuf(fields), '0524', key, iv)


def _rd_varint(b, p):
    v = 0
    sh = 0
    while p < len(b):
        c = b[p]; p += 1
        v |= (c & 0x7F) << sh
        if not (c & 0x80):
            return v, p
        sh += 7
        if sh > 70:
            break
    return v, p


def _wr_varint(o, v):
    v = int(v) & 0xFFFFFFFFFFFFFFFF
    while v >= 0x80:
        o.append((v & 0x7F) | 0x80); v >>= 7
    o.append(v)


def _wr_zig(o, v):
    _wr_varint(o, (int(v) << 1) ^ (int(v) >> 63))


def _wr_str(o, s):
    b = s.encode("utf-8") if isinstance(s, str) else bytes(s)
    _wr_zig(o, len(b)); o.extend(b)


def _wr_byte(o, v):
    o.append(int(v) & 0xFF)


def _put_varint(o, v):
    while v >= 0x80:
        o.append((v & 0x7F) | 0x80); v >>= 7
    o.append(v)


def _put_zig(o, v):
    v = int(v)
    _put_varint(o, ((v << 1) ^ (v >> 63)) & 0xFFFFFFFFFFFFFFFF)


def _put_string(o, s):
    raw = s.encode() if isinstance(s, str) else s
    _put_zig(o, len(raw)); o += raw


def _build_sync_time_ack(server_tick):
    o = bytearray()
    _put_varint(o, int(server_tick) & 0xFFFFFFFF)
    return bytes(o)


def build_ping_body(tick=None):
    if tick is None:
        tick = int(time.time() * 1000) & 0xFFFFFFFF
    o = bytearray()
    _put_zig(o, tick)
    _put_zig(o, 0)
    _put_zig(o, 0)
    _put_zig(o, 0)
    return bytes(o)


def _tea_enc_block(blk, k):
    y, z = struct.unpack("<2I", blk)
    s = 0
    for _ in range(16):
        s = (s + 0x9E3779B9) & 0xFFFFFFFF
        y = (y + ((((z << 4) & 0xFFFFFFFF) + k[0]) ^ (z + s) ^ ((z >> 5) + k[1]))) & 0xFFFFFFFF
        z = (z + ((((y << 4) & 0xFFFFFFFF) + k[2]) ^ (y + s) ^ ((y >> 5) + k[3]))) & 0xFFFFFFFF
    return struct.pack("<2I", y, z)


def _tea_dec_block(blk, k):
    y, z = struct.unpack("<2I", blk)
    s = (0x9E3779B9 << 4) & 0xFFFFFFFF
    for _ in range(16):
        z = (z - ((((y << 4) & 0xFFFFFFFF) + k[2]) ^ (y + s) ^ ((y >> 5) + k[3]))) & 0xFFFFFFFF
        y = (y - ((((z << 4) & 0xFFFFFFFF) + k[0]) ^ (z + s) ^ ((z >> 5) + k[1]))) & 0xFFFFFFFF
        s = (s - 0x9E3779B9) & 0xFFFFFFFF
    return struct.pack("<2I", y, z)


def tea_encrypt(data, key):
    SALT_LEN = 2
    ZERO_LEN = 7
    k = list(struct.unpack("<4I", key[:16]))
    n = 1 + SALT_LEN + len(data) + ZERO_LEN
    r = n % 8
    n += (8 - r if r else 0)
    pad = n - (1 + SALT_LEN + len(data) + ZERO_LEN)
    plain = bytearray(n)
    plain[0] = pad
    plain[1 + pad + SALT_LEN : 1 + pad + SALT_LEN + len(data)] = data
    out = bytearray(n)
    iv_p = iv_c = bytes(8)
    for off in range(0, n, 8):
        blk = bytes(a ^ b for a, b in zip(plain[off:off+8], iv_c))
        c = bytes(a ^ b for a, b in zip(_tea_enc_block(blk, k), iv_p))
        out[off:off+8] = c
        iv_p, iv_c = blk, c
    return bytes(out)


def tea_decrypt(buf, key):
    SALT_LEN = 2
    ZERO_LEN = 7
    if len(buf) < 16 or len(buf) % 8:
        return None
    k = list(struct.unpack("<4I", key[:16]))
    pad = _tea_dec_block(buf[0:8], k)[0] & 7
    out_len = len(buf) - pad - 1 - SALT_LEN - ZERO_LEN
    if out_len < 0:
        return None
    plain = bytearray(len(buf))
    iv_p = iv_c = bytes(8)
    for off in range(0, len(buf), 8):
        c = buf[off:off+8]
        t = bytes(a ^ b for a, b in zip(c, iv_p))
        blk = _tea_dec_block(t, k)
        plain[off:off+8] = bytes(a ^ b for a, b in zip(blk, iv_c))
        iv_p, iv_c = blk, c
    at = 1 + pad + SALT_LEN
    if bytes(plain[at + out_len:]) != bytes(ZERO_LEN):
        return None
    return bytes(plain[at:at + out_len])


def _crc7_table():
    t = []
    for b in range(256):
        c = 0
        for i in range(8):
            top = ((c >> 6) & 1) ^ ((b >> (7 - i)) & 1)
            c = (c << 1) & 0x7F
            if top:
                c ^= 0x09
        t.append(c)
    return t


CRC7 = _crc7_table()


def crc7_byte(crc, b):
    return CRC7[((crc << 1) ^ b) & 0xFF]


def crc7_u16(crc, v):
    return crc7_byte(crc7_byte(crc, v & 0xFF), (v >> 8) & 0xFF)


def crc7_buf(crc, data):
    for b in data:
        crc = CRC7[((crc << 1) ^ b) & 0xFF]
    return crc


def parse_mask(mask):
    if len(mask) != 5:
        return [0, 1, 2, 3, 4]
    o = [int(c) for c in mask]
    return o if sorted(o) == [0, 1, 2, 3, 4] else [0, 1, 2, 3, 4]


def is_reliable(cmd, so):
    if cmd == 2 or not 1 <= so <= 5:
        return False
    return bool((0x13 >> (so - 1)) & 1)


def gen_msg_key(cmd, so):
    if is_reliable(cmd, so):
        return random.randrange(90, 100)
    return random.randrange(100, 110)


def encode_udp(cmd, so, oid, flags, body, key, order):
    reliable = is_reliable(cmd, so)
    payload = tea_encrypt(body, key) if flags & 1 else body
    k = key[0]
    kk = k | (k << 8)
    m = {
        0: so ^ k,
        1: cmd ^ kk,
        2: oid ^ kk,
        3: flags ^ k,
        4: len(payload) ^ kk,
    }
    out = bytearray([gen_msg_key(cmd, so), 0])
    crc = 0
    for fid in order:
        if fid == 2 and not reliable:
            continue
        v = m[fid]
        if fid in (0, 3):
            crc = crc7_byte(crc, v)
            out.append(v)
        else:
            crc = crc7_u16(crc, v)
            out += struct.pack("<H", v)
    out += payload
    out[1] = crc7_buf(crc, payload)
    return bytes(out)


def decode_udp(pkt, key, order):
    if len(pkt) < 8:
        return None
    k  = key[0]
    kk = k | (k << 8)
    mk, crc = pkt[0], pkt[1]
    if not (90 <= mk <= 110):
        return None
    if crc7_buf(0, pkt[2:]) != crc:
        return None
    reliable = mk < 100
    hdr = 10 if reliable else 8
    if len(pkt) < hdr:
        return None
    off = 2
    f   = {2: 0}
    for fid in order:
        if fid == 2 and not reliable:
            continue
        if fid in (0, 3):
            f[fid] = pkt[off] ^ k
            off += 1
        else:
            f[fid] = struct.unpack_from("<H", pkt, off)[0] ^ kk
            off += 2
    payload = pkt[hdr:]
    body = tea_decrypt(payload, key) if f.get(3, 0) & 1 else payload
    return {
        "MsgKey":     mk,
        "Cmd":        f.get(1, 0),
        "OrderID":    f.get(2, 0),
        "Flags":      f.get(3, 0),
        "SendOption": f.get(0, 0),
        "reliable":   reliable,
        "body":       body,
    }


def build_udp_hello(account_id, prefix, key, order):
    raw = f"{int(account_id)}_{prefix}".encode()
    body = struct.pack("<i", len(raw)) + raw + bytes(9)
    return encode_udp(1, 1, 0, 1, body, key, order)


def split_jwt_token(jwt):
    raw = int(len(jwt) * 0.85)
    p1  = raw - (raw % 40)
    while 40 + 100 + p1 > 1300 and p1 > 40:
        p1 -= 40
    return jwt[:p1], jwt[p1:]


def build_join_prepare_body(tok1):
    o = bytearray()
    _put_string(o, tok1)
    return bytes(o)


def build_448_body(
    account_id, match_id, game_mode, map_id,
    country, client_version, client_version_code, client_url,
    session_tag, client_ip, client_fingerprint, token_part2,
    match_mode=2
):
    o = bytearray()
    _wr_varint(o, account_id)
    _wr_varint(o, match_id)
    _wr_byte(o, 1)
    _wr_byte(o, game_mode)
    _wr_varint(o, match_id)
    _wr_byte(o, map_id)
    _wr_byte(o, 0)
    _wr_varint(o, 0)
    _wr_varint(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 1)
    _wr_byte(o, 1)
    _wr_byte(o, 3)
    _wr_byte(o, 1)
    _wr_byte(o, 1)
    _wr_str(o, country)
    _wr_varint(o, 0)
    _wr_byte(o, 1)
    _wr_byte(o, 3)
    _wr_byte(o, 0)
    _wr_byte(o, 1)
    _wr_byte(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 4)
    _wr_str(o, client_version)
    _wr_str(o, client_version_code)
    _wr_str(o, client_url)
    _wr_byte(o, 0)
    _wr_byte(o, 0)
    _wr_varint(o, 0)
    _wr_byte(o, 0)
    _wr_varint(o, 0)
    _wr_str(o, "")
    _wr_byte(o, 1)
    _wr_str(o, "")
    _wr_str(o, "")
    _wr_byte(o, 0)
    _wr_varint(o, 0)
    _wr_varint(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 0)
    _wr_varint(o, 0)
    _wr_str(o, "")
    _wr_varint(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 1)
    _wr_byte(o, 0)
    _wr_byte(o, 0)
    _wr_varint(o, 0)
    _wr_varint(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 1)
    _wr_str(o, "")
    _wr_varint(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 0)
    _wr_byte(o, 3)
    _wr_byte(o, match_mode)
    _wr_byte(o, 0)
    _wr_varint(o, session_tag)
    _wr_byte(o, 2)
    _wr_byte(o, 0)
    _wr_str(o, client_ip)
    _wr_str(o, client_fingerprint)
    _wr_str(o, token_part2)
    return bytes(o)


async def process_game_udp(json_data, account_id, region, game_version, stronghold_raw):
    if not isinstance(json_data, dict):
        return

    f5 = json_data.get(5)
    if not isinstance(f5, dict):
        return

    if not f5.get(2) or not f5.get(4):
        print(f"{Fore.RED}[UDP:{account_id}] missing server_addr/jwt{Style.RESET_ALL}")
        return

    sock = None
    try:
        ip, port     = f5.get(2).split(":")
        port         = int(port)
        udp_key      = bytes.fromhex(f5.get(3))
        order        = parse_mask(str(f5.get(42)) if f5.get(42) else "01234")
        jwt_str      = f5.get(4)
        part1, part2 = split_jwt_token(jwt_str)
        prefix       = "3186"

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setblocking(False)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 20)
        sock.connect((ip, port))

        loop = asyncio.get_running_loop()

        def _log_send(pkt, label):
            print(f"{Fore.GREEN}[UDP:{account_id}] → SEND  {label}  {len(pkt)}B{Style.RESET_ALL}")
            print(f"{Fore.CYAN}  hex: {pkt.hex()}{Style.RESET_ALL}")

        def _log_recv(data, dec):
            if dec:
                cmd  = dec["Cmd"]
                name = MESSAGE_ID_TO_NAME.get(cmd, f"CMD_{cmd}")
                print(f"{Fore.CYAN}[UDP:{account_id}] ← RECV  Cmd={cmd} ({name})  {len(data)}B  reliable={dec['reliable']}  oid={dec['OrderID']}{Style.RESET_ALL}")
            else:
                print(f"{Fore.MAGENTA}[UDP:{account_id}] ← RECV  {len(data)}B (undecoded){Style.RESET_ALL}")
            print(f"{Fore.YELLOW}  hex: {data.hex()}{Style.RESET_ALL}")

        hello = build_udp_hello(json_data.get(1), prefix, udp_key, order)
        await loop.sock_sendall(sock, hello)
        _log_send(hello, "Cmd=1 (HELLO)")

        got_server_hello = False
        got_server_ack   = False
        deadline_hello   = loop.time() + 15.0
        last_send_hello  = loop.time()
        acked_hello_oids = set()

        while loop.time() < deadline_hello and not (got_server_hello and got_server_ack):
            try:
                data = await asyncio.wait_for(loop.sock_recv(sock, 65535), timeout=0.5)
            except asyncio.TimeoutError:
                if loop.time() - last_send_hello >= 1.0:
                    await loop.sock_sendall(sock, hello)
                    _log_send(hello, "Cmd=1 (HELLO) retry")
                    last_send_hello = loop.time()
                continue

            dec = decode_udp(data, udp_key, order)
            _log_recv(data, dec)
            if dec is None:
                continue

            if dec["Cmd"] == 1 and not got_server_hello:
                got_server_hello = True
                if dec["OrderID"] not in acked_hello_oids:
                    acked_hello_oids.add(dec["OrderID"])
                    ack_pkt = encode_udp(2, 0, 0, 0, bytes([1, 0]), udp_key, order)
                    await loop.sock_sendall(sock, ack_pkt)
                    _log_send(ack_pkt, "Cmd=2 (ACK for server HELLO)")

            if dec["Cmd"] == 2 and not got_server_ack and not got_server_hello:
                got_server_ack = True
                print(f"{Fore.GREEN}[UDP:{account_id}] our HELLO acked by server{Style.RESET_ALL}")

            if got_server_hello and not got_server_ack:
                got_server_ack = True
                print(f"{Fore.GREEN}[UDP:{account_id}] our HELLO acked by server{Style.RESET_ALL}")

        if not (got_server_hello and got_server_ack):
            print(f"{Fore.RED}[UDP:{account_id}] HELLO handshake incomplete — abort{Style.RESET_ALL}")
            return

        print(f"{Fore.GREEN}[UDP:{account_id}] HELLO handshake complete{Style.RESET_ALL}")

        pkt_447 = encode_udp(447, 2, 0, 1, build_join_prepare_body(part1), udp_key, order)
        await loop.sock_sendall(sock, pkt_447)
        _log_send(pkt_447, f"Cmd=447 (JOIN_PREPARE)  {len(part1)}B")

        got_ack_447  = False
        deadline_447 = loop.time() + 10.0
        last_447     = loop.time()
        acked_oids   = set()

        while loop.time() < deadline_447 and not got_ack_447:
            try:
                data = await asyncio.wait_for(loop.sock_recv(sock, 65535), timeout=0.3)
            except asyncio.TimeoutError:
                if loop.time() - last_447 >= 1.0:
                    await loop.sock_sendall(sock, pkt_447)
                    _log_send(pkt_447, "Cmd=447 (JOIN_PREPARE) resend")
                    last_447 = loop.time()
                continue

            dec = decode_udp(data, udp_key, order)
            _log_recv(data, dec)
            if dec is None:
                continue

            if dec["Cmd"] == 2:
                got_ack_447 = True
                print(f"{Fore.GREEN}[UDP:{account_id}] 447 ACK received{Style.RESET_ALL}")
                break

            if dec["reliable"] and dec["OrderID"] not in acked_oids:
                acked_oids.add(dec["OrderID"])
                req = (dec["OrderID"] + 1) & 0xFFFF
                ack_pkt = encode_udp(2, 0, 0, 0, struct.pack("<H", req), udp_key, order)
                await loop.sock_sendall(sock, ack_pkt)
                _log_send(ack_pkt, f"Cmd=2 (ACK)  req={req}")

        if not got_ack_447:
            print(f"{Fore.RED}[UDP:{account_id}] 447 no ACK — abort{Style.RESET_ALL}")
            return

        if isinstance(stronghold_raw, (bytes, bytearray)):
            stronghold_str = stronghold_raw.decode("utf-8", errors="ignore")
        else:
            stronghold_str = str(stronghold_raw) if stronghold_raw else "csoversea.stronghold.freefiremobile.com;0.0.0.0;34.126.76.45;34.87.177.14;34.87.170.230;35.185.183.57"

        fingerprint = "d21389b1e7a092f0d6516dbc3733e7e74467eacf82869f1d7ca440f94d594201"

        body_448 = build_448_body(
            account_id          = int(json_data.get(1)),
            match_id            = int(f5.get(1)),
            game_mode           = int(f5.get(7)),
            map_id              = int(f5.get(6)),
            country             = str(region),
            client_version      = str(game_version),
            client_version_code = "2019121229",
            client_url          = stronghold_str,
            session_tag         = int(time.time() * 1_000_000) & 0xFFFFFFFFFFFFFFFF,
            client_ip           = str(ip),
            client_fingerprint  = fingerprint,
            token_part2         = part2,
        )
        pkt_448 = encode_udp(448, 2, 1, 1, body_448, udp_key, order)
        await loop.sock_sendall(sock, pkt_448)
        _log_send(pkt_448, f"Cmd=448 (JOIN_POST)  {len(body_448)}B")

        acc_id = json_data.get(1) or account_id or 0
        gmode  = int(f5.get(7) or 8)
        ms = move_new_state(acc_id, mode_name="BR_RANK", game_mode=gmode)
        ms["account_id"] = account_id
        ms["start_time"] = loop.time()

        def _send(cmd, so, oid, flags, body):
            try:
                pkt = encode_udp(cmd, so, oid, flags, body, udp_key, order)
                try:
                    sock.send(pkt)
                except BlockingIOError:
                    pass
                except Exception:
                    pass
                return pkt
            except Exception:
                return None

        async def _send_move(new_pos, old_pos, yaw):
            dx  = new_pos[0] - old_pos[0]
            dz  = new_pos[2] - old_pos[2]
            d   = math.hypot(dx, dz)
            rad = math.radians(yaw)
            fx, fz = math.sin(rad), math.cos(rad)
            if d >= 1:
                ux, uz = dx / d, dz / d
                vel    = (int(ux * 500), 0, int(uz * 500))
                tdir   = (int(ux * 100), int(uz * 100))
                pose   = 7
            else:
                vel    = (0, 0, 0)
                tdir   = (int(fx * 100), int(fz * 100))
                pose   = 4
            body = build_player_state_2001(
                pid  = move_pid(ms),
                pos  = new_pos,
                rot  = (0, 0, 100),
                tdir = tdir,
                vel  = vel,
                aim  = (fx, 0.0, fz),
                st   = move_server_time(ms, loop.time()),
                pose = pose,
                ping = 1000,
            )
            pkt = encode_udp(2001, 0, 0, 0, body, udp_key, order)
            try:
                await loop.sock_sendall(sock, pkt)
            except Exception as e:
                print(f"[UDP:{account_id}] move send error: {e}", flush=True)

        async def _move_tick_async(now):
            try:
                if not ms.get("alive", True):
                    return
                if ms["my_pos"] is None and (now - ms.get("start_time", now)) < 3.0:
                    return
                new_pos, _dist, moving = move_plan(ms, now)
                old_pos = ms["my_pos"]
                ms["my_pos"] = new_pos
                yaw = move_next_yaw(ms)
                await _send_move(new_pos, old_pos, yaw)
                ms["ticks"] = ms.get("ticks", 0) + 1
                if ms["ticks"] == 1 or ms["ticks"] % 15 == 0:
                    speed   = 500 if moving else 0
                    mates   = sum(1 for s in ms["players"] if move_is_teammate(ms, s))
                    enemies = len(ms["players"]) - mates
                    near    = move_is_near_enemy(ms, threshold=5000.0)
                    spin_str = " | SPIN (NEAR ENEMY!)" if near else " | SPIN"
                    print(f"[{ms.get('mode_name','BR_RANK')}:{account_id}] [MOVE] "
                          f"Tick={ms['ticks']} | Pos={new_pos} | "
                          f"Enemies={enemies} | Mates={mates} | "
                          f"Yaw={yaw:.1f}° | Speed={speed}{spin_str}", flush=True)
            except Exception as e:
                ms["errors"] = ms.get("errors", 0) + 1
                if ms["errors"] <= 10:
                    print(f"[UDP:{account_id}] move tick error: {e}", flush=True)

        main_acked_oids = set()
        game_over       = asyncio.Event()
        t_start         = loop.time()

        async def _recv_loop():
            last_recv = loop.time()
            NO_DATA_TIMEOUT = 30.0

            while not game_over.is_set():
                try:
                    data = await asyncio.wait_for(loop.sock_recv(sock, 65535), timeout=1.0)
                except asyncio.TimeoutError:
                    if loop.time() - last_recv > NO_DATA_TIMEOUT:
                        print(f"{Fore.YELLOW}[UDP:{account_id}] No data for {NO_DATA_TIMEOUT}s — closing connection{Style.RESET_ALL}")
                        game_over.set()
                        break
                    continue
                except Exception as e:
                    print(f"{Fore.RED}[UDP:{account_id}] recv error: {e}{Style.RESET_ALL}")
                    game_over.set()
                    break

                last_recv = loop.time()

                dec = decode_udp(data, udp_key, order)
                _log_recv(data, dec)
                if dec is None:
                    continue

                cmd  = dec["Cmd"]
                oid  = dec["OrderID"]
                body = dec["body"]

                if dec["reliable"] and oid not in main_acked_oids:
                    main_acked_oids.add(oid)
                    req = (oid + 1) & 0xFFFF
                    ack_pkt = encode_udp(2, 0, 0, 0, struct.pack("<H", req), udp_key, order)
                    try:
                        await loop.sock_sendall(sock, ack_pkt)
                        _log_send(ack_pkt, f"Cmd=2 (ACK)  req={req}")
                    except Exception:
                        pass

                if cmd == 103:
                    print(f"{Fore.RED}[UDP:{account_id}] MATCH END — closing connection{Style.RESET_ALL}")
                    game_over.set()
                    break

                if body is not None:
                    move_dispatch(ms, cmd, body, loop.time(), _send)

            print(f"{Fore.YELLOW}[UDP:{account_id}] recv_loop exited{Style.RESET_ALL}")

        async def _move_loop():
            next_ping = loop.time() + 4.0
            next_move = loop.time() + MOVE_INTERVAL

            while not game_over.is_set():
                now = loop.time()

                if now >= next_ping:
                    try:
                        ping_pkt = encode_udp(3, 0, 0, 0, build_ping_body(), udp_key, order)
                        await loop.sock_sendall(sock, ping_pkt)
                    except Exception:
                        pass
                    next_ping = now + 4.0

                if now >= next_move:
                    next_move += MOVE_INTERVAL
                    if next_move < now:
                        next_move = now + MOVE_INTERVAL
                    await _move_tick_async(now)

                if ms["my_id"] is None and not ms.get("warned_join", False) and (now - t_start) > 8.0:
                    ms["warned_join"] = True
                    print(f"[UDP:{account_id}] [MOVE] Fallback ID 0x{move_pid(ms):08X} active", flush=True)

                sleep_sec = min(next_move, next_ping) - loop.time()
                if sleep_sec > 0:
                    try:
                        await asyncio.wait_for(game_over.wait(), timeout=sleep_sec)
                        break
                    except asyncio.TimeoutError:
                        pass

            print(f"{Fore.YELLOW}[UDP:{account_id}] move_loop exited{Style.RESET_ALL}")

        recv_task = asyncio.create_task(_recv_loop())
        move_task = asyncio.create_task(_move_loop())

        try:
            await asyncio.gather(recv_task, move_task)
        except Exception as e:
            print(f"{Fore.RED}[UDP:{account_id}] gather error: {e}{Style.RESET_ALL}")
        finally:
            recv_task.cancel()
            move_task.cancel()
            for t in (recv_task, move_task):
                try:
                    await t
                except (asyncio.CancelledError, Exception):
                    pass

    except Exception as e:
        print(f"{Fore.RED}[UDP:{account_id}] error: {e}{Style.RESET_ALL}")
        import traceback; traceback.print_exc()
    finally:
        if sock:
            try:
                sock.close()
            except Exception:
                pass


def start_solo_lw(account_id, region, game_version, key, iv):
    fields = {
        "1": 1,
        "2": {
            "1": "b'\\x0b'",
            "2": 43,
            "7": [
                {
                    "1": "IDC1",
                    "2": 9,
                    "3": str(region)
                },
                {
                    "1": "IDC2",
                    "2": 29,
                    "3": str(region)
                },
                {
                    "1": "IDC3",
                    "2": 60,
                    "3": str(region)
                }
            ],
            "8": 1,
            "9": "b\"\\x01\\t\\n\\x0b\\x12\\x19 ')\"",
            "11": 1,
            "12": {
                "1": "088B823F7EA964D7020101000000000D0014000100060002F8E7584E0F000000467625141100000138e848dc0e748c3f6aa04d81000000ff00000100cacfa16d",
                "2": 51,
                "3": "b'\\x7fXTP\\x10\\x05\\x02E\\x06QQ\\x0c\\x01\\n\\x06P\\x03TZ\\r\\t\\n\\x0c\\x04\\x0e\\r\\x04\\x05\\x05\\x00\\x01\\x05\\x02\\r\\x04[\\x01W\\x07W\\x1a\\x05\\x01O|\\\\HAJ\\x1c\\x02\\x15\\x05\\x19\\x10\\x08\\x03D\\x05Uzp\\n[hBc~rgJBpoZyw\\x0fw\\x00`x\\x06{t\\t\\x13\\x02E{UgRrQtN\\x7fg~v^TwrKRzQ\\\\[[YT`C\\x0f\\x1aR_]M\\x1ek}\\x1esBI\\x05LdkfH\\x05@@WCXEd\\x12KpMD\\rkv|[Fk\\x1eN\\r\\x0e\\x17\\x03\\nHZrM`mEWwHUnU_\\tzlA\\x18\\x02gr@jAwva\\x08\\x10\\x0cNM\\x03`\\x1cRbj\\x1ai\\rvJnZ@RCq^J\\x1f|\\x12[H@x\\x0c\\x1b\\x07Ops[pZKASsY\\x1c\\r@xc\\x03~N@@rYSU\\x0ea}\\x0e\\x1a\\x08D\\x02YaG_GIg{BrsTl\\x04HE|`oCum\\x7fUxl\\t\\x13\\x02\\x01MpOy~An\\x04U\\x0b\\x01Y\\n}IRtT@dj`B^daX\\x02\\x04\\x17\\x03Oq\\x1a\\tQ`g\\x03}B\\x1b\\x01_\\x05Pc\\x06UG\\x12[\\x03t\\x12w\\x13b\\x03\\t\\x11\\rHVJ~PO\\x7fju\\x03hm\\x05Ahh~\\x00`@Q\\x16GJ\\x04~t}\\x08\\x10\\x06\\x02EEw\\x05\\x12PQG}S~K_egKCM\\x04\\x04L|\\nAY|Np\\x05\\x16\\x06H]OGY{__StAVGT\\x1fdtQA[\\x7fbC\\x1d\\x00`jD\\x04'",
                "4": "z_]\\",
                "6": 12,
                "7": "b'\\x17vt\\rc\\x03\\x17\\x1d'",
                "8": str(game_version),
                "9": 3,
                "10": 1,
                "11": "b'\\x03bbSQ6yem94DMAtV2KyoVlStlRFBuPFciWfcJrVxuReL/4t1d+j3nMvO1f1VJYcd2d/mRvOrMSGQmFqxsq2yhqa4/Q2A1rddZdduFywnoPzNTGMS/+mXfyATpRcY9tsLhfNN+iZsNRogspIj4T/3xGeEsFzdkYEOyn2vPmPEHBy/6iyzT6N6seVxYBA1xwkawdeNZx6SAN23Qh5wu3gkHUXIM+1P8w+WVIUJzUcq6cc9HnXuIh9ewBIA/6W5cMLzIoYWVzdemQX0gZNFeNvlRxMLozmNxCptLVO2SXNCs0fdnSH/9TtRJJVCEFESWqJJ9zQdcrRDKYW5hzXiU28b0k1v27CTg4230qCIQeM/FV7YLBAOFvmQmA3Arp+R9AMrzEqwnMf1Khhq+TJS9x74/LyW/ajgHcbwruc17mO2ziZ1qUfcMpnFYHFsElR/wJiEvA2by5n4Gefjr4uqPSbrDiic2h9HrBu/YqFv8+put3KtEV3FEia5hpmArklxl+BDS7WH+cHZb36dpJ8ZqEIpV+T4cLaGZyd1c5rTQRfWx4eUxovmNSHx7wYDxceFZ5Du6aiJYi0NCHpuxyoYSRe7UKrMpMoiU/7KUJQKVLE9e5afA6KCTkjYbCg/1YsAOyg8PqWDJq2+FZoPVoEZPHD0fFECclt214KZ3VMsQ7NuB9ZaKfbonEqU3IgBAo5zdAS4f7FCjhNhrt3s='"
            },
            "20": [
                {
                    "1": 3,
                    "2": 394
                },
                {
                    "1": 4,
                    "2": 391
                },
                {
                    "1": 5,
                    "2": 192
                },
                {
                    "1": 29,
                    "2": 204
                },
                {
                    "1": 22,
                    "2": 120
                },
                {
                    "1": 14,
                    "2": 175
                },
                "b'\\x08\\x15'"
            ],
            "21": "a_6534489873065906362"
        }
    }

    return create_packet(encode_protobuf(fields), '0324', key, iv)


def exit_team(account_id, key, iv):
    fields = {
        1: 7,
        2: {
            1: int(account_id)
        }
    }

    return create_packet(encode_protobuf(fields), '0524', key, iv)


def create_br_evolution_team(region, game_version, key, iv):
    fields = {
        "1": 1,
        "2": {
            "2": "b'\\x01'",
            "3": 85,
            "4": 3,
            "5": "en",
            "8": [
                {
                    "1": "IDC2",
                    "2": 18446744073709551615,
                    "3": str(region)
                },
                {
                    "1": "IDC3",
                    "2": 18446744073709551615,
                    "3": str(region)
                },
                {
                    "1": "IDC1",
                    "2": 18446744073709551615,
                    "3": str(region)
                }
            ],
            "9": 1,
            "10": "b'\\x01\\x07\\t\\n\\x0b\\x12\\x19\\x1a \"\\')'",
            "11": 1,
            "13": 1,
            "14": {
                "1": "088B823F75E72D5402010100000000010013000200100002E0D167540F000000467625141100000138e848dc0e748c3f6aa04d81000000ff00000100cacfa16d",
                "2": 43,
                "3": "b'\\x7fX[V\\x17\\t\\x07E\\x05TS\\x0c\\x01\\x05\\x00W\\x0fQZ\\x0e\\x0c\\x08\\x0c\\x04\\x01\\x0b\\x03\\t\\x00\\x00\\x02\\x00\\x00\\r\\x04T\\x07P\\x0bR\\x1a\\x06\\x04M|\\\\GGM\\x10\\x07\\x15\\x06\\x1c\\x12\\x08\\x03K\\x03Rvu\\nXm@c~}aMNuoY|u\\x0fw\\x0ff\\x7f\\n~t\\n\\x16\\x00E{ZaU~TtMze~vQRp~NRyT^[[VRgO\\n\\x1aQZ_M\\x1ed{\\x19\\x7fGI\\x06IfkfG\\x03GLRC[@f\\x12K\\x7fKC\\x01nv\\x7f^Dk\\x1eA\\x0b\\t\\x1b\\x06\\nK_pM`bCP{MUmP]\\tzcG\\x1f\\x0ebrCoCwvn\\x0e\\x17\\x00KM\\x00e\\x1eRbe\\x1cn\\x01sJm_BRC~XM\\x13y\\x12XMBx\\x0c\\x14\\x01H|v[s_IAS|_\\x1b\\x01Ex`\\x06|N@Ot^_P\\x0ebx\\x0c\\x1a\\x08K\\x04^mB_DLe{B}uS`\\x01HFyboCzkxY}l\\n\\x16\\x00\\x01M\\x7fI~rDn\\x07P\\t\\x01Y\\x05{N^qTCah`BQbfT\\x07\\x04\\x14\\x06Mq\\x1a\\x06Wgk\\x06}A\\x1e\\x03_\\x05_e\\x01YB\\x12X\\x06v\\x12w\\x1cd\\x04\\x05\\x14\\rKSH~P@ymy\\x06hn\\x00Chhq\\x06gLT\\x16DO\\x06~tr\\x0e\\x17\\n\\x07EFr\\x07\\x12P^Az_{K\\\\`eKCB\\x02\\x03@y\\nB\\\\~Np\\n\\x10\\x01DXOD\\\\y__\\\\rFZBT\\x1cavQATyeO\\x18\\x00coF\\x04'",
                "4": "yZ_\\",
                "6": 12,
                "7": "b'\\x17\\x00\\x0c}Xe`\\x15\\x1d'",
                "8": str(game_version),
                "9": 3,
                "10": 1,
                "11": "b'\\x03bbSQ69FffPcRAdV2KyoVlQ9A7D7vFHmHKb+QNR0P/OO+dIWBLA2zgQ/uYw1wb+KaMHwTzDL3iPt6H4TxAcHoCElgUNTMsp3rZtE9gezzw1PNViHXclpnXQlCPDZ3GFSpeIRpgS8mvmxG43RdPmibe0G2rrBloBr5YcPCr0GS0+3ULe0NW+EuhsEQagECjD7xiI7aCEGPto2/PkH3GuN45xRK9MZqvKFc24TucPL29R3m3RxCKAlJbBrRvo5uB760+9WQluDjY+m9ceHe/BSnT/su4VL7WXu1ULm42mKklTnn7qW/Gn7s3thxaRXgIxBU8ISjyW/spYFw6qhmAT2hfyC/2VMW4gjy6bL9xlXfjPwU7dHg8eK8Cof7hvFX5mG69FTyuzR0EpNcryjFeVioRFC7eZVrcNfMCIlIfVZTAUGHgGzeqHQ5ERSbd2Ju/iC6Xg25txeleLLgEeaFerrfX4dGsocndVish4TV+CjLzJEbFnU27CdcsxEYpaXhe063SP//LbUb/ensKPwkMbhVW7oaBWi7df0zgDk69xNsB2NsRmLDHzS9duo1RAdwUugs4VB0YrNOJRnMzdxonQWprBwWgun/eKC8OaiPBXzhRDbooFxHWzwAKloePHUIrwd89xizOks='"
            },
            "19": 329,
            "21": "b'7OR\\x19'",
            "24": [
                {
                    "1": 3,
                    "2": 394
                },
                {
                    "1": 4,
                    "2": 391
                },
                {
                    "1": 5,
                    "2": 192
                },
                {
                    "1": 29,
                    "2": 204
                },
                {
                    "1": 22,
                    "2": 120
                },
                {
                    "1": 14,
                    "2": 175
                },
                "b'\\x08\\x15'"
            ],
            "27": "a_6534489873065906362",
            "30": "https://dl-sg-production.freefiremobile.com/D5A73B5E05EC88BB7181_7104104913_107_1767710870_0"
        }
    }

    return create_packet(encode_protobuf(fields), '0524', key, iv)


def start_br_evolution(account_id, region, key, iv):
    fields = {
        1: 9,
        2: {
            1: int(account_id),
            7: [
                {
                    "1": "IDC2",
                    "2": 18446744073709551615,
                    "3": str(region)
                },
                {
                    "1": "IDC3",
                    "2": 18446744073709551615,
                    "3": str(region)
                },
                {
                    "1": "IDC1",
                    "2": 18446744073709551615,
                    "3": str(region)
                }
            ]
        }
    }

    return create_packet(encode_protobuf(fields), '0524', key, iv)


def create_team_cs_rank(region, game_version, key, iv):
    fields = {
        "1": 1,
        "2": {
            "2": "b'\\x01'",
            "3": 15,
            "4": 3,
            "5": "en",
            "8": [
                {
                    "1": "IDC1",
                    "2": 48,
                    "3": str(region)
                },
                {
                    "1": "IDC2",
                    "2": 76,
                    "3": str(region)
                },
                {
                    "1": "IDC3",
                    "2": 99,
                    "3": str(region)
                }
            ],
            "9": 6,
            "10": "b\"\\x01\\x07\\t\\n\\x0b\\x12\\x19\\x1a ')\"",
            "11": 1,
            "13": 1,
            "14": {
                "1": "08F9A33B6E779711020427022222000000800003007D002FA91B08810D9B1C44467625140001040c38e848dc0e748c3f6aa04d81000000ff0b0e0702cacfa16d",
                "2": 333,
                "3": "b'\\x7fXY]\\x12\\x03\\x03L\\x02RR\\x0c\\x01\\x07\\x0bR\\x05US\\t\\n\\t\\x0c\\x04\\x03\\x00\\x06\\x03\\x04\\t\\x05\\x06\\x01\\r\\x04V\\x0cU\\x01V\\x13\\x01\\x02L|\\\\ELH\\x1a\\x03\\x1c\\x01\\x1a\\x13\\x08\\x03I\\x08W|q\\x03_kAc~\\x7fjHDqf^zt\\x0fw\\rmz\\x00z}\\r\\x10\\x01E{XjPtP}J|d~vSYutJ[~R_[[TYbE\\x0e\\x13V\\\\^M\\x1efp\\x1cuC@\\x01OgkfE\\x08BFVJ\\\\Fg\\x12K}@F\\x0bj\\x7fxXEk\\x1eC\\x00\\x0c\\x11\\x02\\x03L|qWCgB~QK@Jw\\x01Nb\\x02K~~ii\\x7fF\\x08RZ\\x05\\x12\\nOD\\x07c\\x1fRbg\\x17k\\x0bwCjYCRC|SH\\x19}\\x1b_KCx\\x0c\\x16\\nM\\x1dkbSBvCEswS\\x00ctk~\\x7fpfl\\x05zDEif\\r\\x1a\\x08I~hF\\\\gEGc\\\\fKE\\x07rtgD_Z\\x05L~z\\x7fY_\\r\\x10\\x01\\x01MQ\\x7frq\\x1cv\\x04\\x04I|\\x1aGKUkQ\\t^cgzgGb\\x03\\x07\\r\\x13\\x00Lq\\x1a\\x04\\\\ba\\x02tF\\x18\\x02_\\x05]n\\x04SF\\x1b_\\x00w\\x12w\\x1eo\\x01\\x0f\\x10\\x04LUI~PBrhs\\x02ai\\x06Bhhs\\rbFP\\x1fCI\\x07~tp\\x05\\x12\\x00\\x03LAt\\x06\\x12P\\\\J\\x7fU\\x7fB[fdKC@\\t\\x06J}\\x03EZ\\x7fNp\\x08\\x1b\\x04N\\\\FCZx__^yCPF]\\x1bgwQAVr`E\\x1c\\tdiG\\x04'",
                "4": "~\\^\\",
                "6": 12,
                "7": "b'\\x1cgPjwR\\x05\\x14\\x1d'",
                "8": str(game_version),
                "9": 3,
                "10": 1,
                "11": "b'\\x03bbSQ685GwGvEAtV2KyoVlRUWPioSjSwmlRKnCdyqJ6fOuzhrK7rd9zSBxZo3TEckEL2+OmZj+DDvXsVwn1emWV9Z9MFLCV4F43tG3Qux7wOvq+HCD7J7NDl13Piv5VshY6+1AJH481tcAJwoQxK4cJ+fcK2FvTZO4cSCPNhwPyG23hBRthYTFttGn9klO3Nfnp7k8P2qWlMZruQKJmErq3lchl6tC1bMtKauo+5zITgFSDa90vCCPKoUwt5+EWHp5wSKFT3rBL7dtQWubehBoudiBTbsilUhbV0+KimhcMtll4pCyEMnKTRVSD+c92tPdXmf/O01ibdR7JwwFeXn6rpeXOg7i6fhfZ5DEtSq1eSC0he0xt6wtLwMh8/beAAaxsUiwfx2Bggfst3Nks80E7t51iyH7sAXC6ALZY56jhSoMJxbaylApKP8cAPBX45duu4lAo2JAGUab7WWLnh4Zge0iH8qmDqf2vDG7NftZRmf0yVpemZgPJhE8/e37K2//+ee/sYvwhjvv9PxIAf1IWb6VPWIrxAW5M25vs+CvZNq+rs091Nux7PjprZvteaCMi8wLHmT0F31VMQhNYl3rWgoqPctIhcZi/9/1iq4AAoLioDD95RNr9UmiEpg0MYUVj15PCveu12i0jf5dPg7R6i5CA1h0xgN/qBz1yueUAsAAkfMzWRvmF+2Ds8gsluB'"
            },
            "19": 324,
            "21": "b'7OR\\x19U'",
            "24": [
                {
                    "1": 3,
                    "2": 394
                },
                {
                    "1": 4,
                    "2": 391
                },
                {
                    "1": 5,
                    "2": 192
                },
                {
                    "1": 29,
                    "2": 204
                },
                {
                    "1": 22,
                    "2": 120
                },
                {
                    "1": 14,
                    "2": 175
                },
                {
                    "1": 21
                }
            ],
            "27": "a_6534489873065906362",
            "30": "https://dl-sg-production.freefiremobile.com/D5A73B5E05EC88BB7181_7104104913_107_1767710870_0"
        }
    }

    return create_packet(encode_protobuf(fields), '0524', key, iv)


def start_game(account_id, key, iv):
    fields = {
        1: 9,
        2: {
            1: account_id,
        },
    }

    return create_packet(encode_protobuf(fields), '0524', key, iv)


def send_chat(sender_uid, chat_id, chat_type, message, chat_key, key, iv, account_id):
    fields = {
        1: int(account_id),
        2: int(chat_id),
        3: int(chat_type),
        4: str(message) if message else None,
        5: int(datetime.now().timestamp()),
        8: str(chat_key) if chat_key else None,
        9: {
            1: "Zesty-PVP",
            2: 902037031,
            3: 901037021,
            4: 312,
            5: 827001005,
            8: "Zesty-PVP",
            10: 1,
            11: 554,
            13: {1: 2},
            14: {1: int(account_id), 2: 8, 3: b"\x01\x06\x02"},
            18: {1: int(account_id), 3: 6, 4: ""}
        },
        10: "en",
        13: {
            1: "https://lh3.googleusercontent.com/a/ACg8ocKUtmlPUNJL7Tk9jW7Unh4Y1UGAPQcVWEV9mxVsPibjK-9ngw=s96-c",
            2: 1, 3: 1
        },
        14: {1: {1: 1, 2: 4, 3: 15, 4: 1, 5: int(datetime.now().timestamp()), 6: "BD"}}
    }
    proto = create_proto(fields).hex()
    proto = "080112" + encrypt_chat_packet(len(proto) // 2, Tp='msg') + proto
    return create_packet(proto, "1224", key, iv)


def encrypt_chat_packet(H, Tp):
    e, H = [], int(H)
    while H:
        e.append((H & 0x7F) | (0x80 if H > 0x7F else 0))
        H >>= 7
    return bytes(e).hex() if Tp == 'msg' else None


def create_vr(n):
    if n < 0:
        return b''
    out = []
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def create_variant(field, value):
    return create_vr((field << 3) | 0) + create_vr(value)


def create_length(field, value):
    header = (field << 3) | 2
    encoded = value.encode() if isinstance(value, str) else value
    return create_vr(header) + create_vr(len(encoded)) + encoded


def create_proto(fields):
    out = bytearray()
    for field, value in fields.items():
        if isinstance(field, str):
            field = int(field)
        if isinstance(value, dict):
            out.extend(create_length(field, create_proto(value)))
        elif isinstance(value, int):
            out.extend(create_variant(field, value))
        elif isinstance(value, (str, bytes)):
            out.extend(create_length(field, value))
    return bytes(out)


async def process_0300(json_data, account_id, region, game_version, stronghold_raw):
    if not isinstance(json_data, dict):
        return
    f4 = json_data.get(4)
    f5 = json_data.get(5) if isinstance(json_data.get(5), dict) else None
    if not f5:
        return

    if f4 == 11:
        tag = f"{Fore.CYAN}[QUEUE:{account_id}]{Style.RESET_ALL}"
        try:
            acc_id   = json_data.get(1)
            map_id   = f5.get(1)
            mode_id  = f5.get(2)
            sub_type = f5.get(5)

            MODE_NAMES = {1: "Battle Royale", 15: "Clash Squad", 43: "Lone Wolf", 62: "Social Island", 23: "Training Ground"}
            BR_TYPE = {1: "Normal", 2: "Ranked"}
            CS_TYPE = {1: "Normal", 6: "Ranked"}
            LW_TYPE = {1: "Normal", 2: "Normal", 5: "Normal"}
            mode_name = MODE_NAMES.get(mode_id, f"Unknown ({mode_id})")

            if mode_id == 1:
                sub_label = BR_TYPE.get(sub_type, f"type={sub_type}")
            elif mode_id == 15:
                sub_label = CS_TYPE.get(sub_type, f"type={sub_type}")
            elif mode_id == 43:
                sub_label = LW_TYPE.get(sub_type, f"type={sub_type}")
            else:
                sub_label = f"type={sub_type}"

            print(f"{tag} {Fore.CYAN}QUEUE INFO{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}account_id :{Style.RESET_ALL} {Fore.YELLOW}{acc_id}{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}mode       :{Style.RESET_ALL} {Fore.MAGENTA}{mode_name}{Style.RESET_ALL} ({sub_label})")
            print(f"{tag} {Fore.GREEN}map_id     :{Style.RESET_ALL} {Fore.YELLOW}{map_id}{Style.RESET_ALL}")
        except Exception as e:
            print(f"{tag} {Fore.RED}ERROR: {e}{Style.RESET_ALL}")
        return

    if f4 == 5:
        tag = f"{Fore.GREEN}[MATCH:{account_id}]{Style.RESET_ALL}"
        try:
            acc_id      = json_data.get(1)
            match_id    = f5.get(1)
            match_id2   = f5.get(36)
            server_addr = f5.get(2)
            token       = f5.get(3)
            jwt         = f5.get(4)
            map_val     = f5.get(6)
            mode_val    = f5.get(7)
            match_type  = f5.get(8)
            idc         = f5.get(42)
            clan_info   = f5.get(38)
            clan_id_m   = clan_info.get(1) if isinstance(clan_info, dict) else None
            clan_name_m = clan_info.get(2) if isinstance(clan_info, dict) else None

            MODE_NAMES = {1: "Battle Royale", 15: "Clash Squad", 43: "Lone Wolf", 62: "Social Island", 23: "Training Ground"}
            mode_name = MODE_NAMES.get(mode_val, f"Unknown ({mode_val})")

            print(f"{tag} {Fore.CYAN}MATCH FOUND{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}account_id :{Style.RESET_ALL} {Fore.YELLOW}{acc_id}{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}match_id   :{Style.RESET_ALL} {Fore.YELLOW}{match_id}{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}match_id2  :{Style.RESET_ALL} {Fore.YELLOW}{match_id2}{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}server     :{Style.RESET_ALL} {Fore.MAGENTA}{server_addr}{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}key        :{Style.RESET_ALL} {Fore.BLUE}{token}{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}jwt        :{Style.RESET_ALL} {Fore.BLUE}{jwt}{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}map_id     :{Style.RESET_ALL} {Fore.YELLOW}{map_val}{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}mode       :{Style.RESET_ALL} {Fore.MAGENTA}{mode_val} ({mode_name}){Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}match_type :{Style.RESET_ALL} {Fore.YELLOW}{match_type}{Style.RESET_ALL}")
            print(f"{tag} {Fore.GREEN}musk       :{Style.RESET_ALL} {Fore.YELLOW}{idc}{Style.RESET_ALL}")

            if clan_id_m:
                print(f"{tag} {Fore.CYAN}OPPONENT CLAN{Style.RESET_ALL}")
                print(f"{tag} {Fore.GREEN}clan_id    :{Style.RESET_ALL} {Fore.BLUE}{clan_id_m}{Style.RESET_ALL}")
                print(f"{tag} {Fore.GREEN}clan_name  :{Style.RESET_ALL} {Fore.BLUE}{clan_name_m}{Style.RESET_ALL}")

            _spawn_match(json_data, account_id, region, game_version, stronghold_raw)

        except Exception as e:
            print(f"{tag} {Fore.RED}ERROR: {e}{Style.RESET_ALL}")
        return


async def process_0500(json_data, account_id, game_version, region, key, iv, chat_writer, online_writer, shared=None):
    if not isinstance(json_data, dict):
        return
    f1 = json_data.get(1)
    f2 = json_data.get(2)
    f4 = json_data.get(4)
    f5 = json_data.get(5) if isinstance(json_data.get(5), dict) else None

    if f1 != account_id:
        return

    if f2 == 5 and f4 == 3 and f5:
        owner_uid   = f5.get(1)
        f2_inner    = f5.get(2) if isinstance(f5.get(2), dict) else {}
        inviter_uid = f2_inner.get(1)
        group_id    = f5.get(8)
        if not isinstance(inviter_uid, int) or inviter_uid <= 0:
            inviter_uid = owner_uid
        if not isinstance(owner_uid, int) or owner_uid <= 0:
            return
        accept_now = accept_all_team_invite or (owner_uid in admin_uids) or (inviter_uid in admin_uids)
        print(f"{Fore.CYAN}[ONLINE:{account_id}]{Style.RESET_ALL} {Fore.GREEN}Team invite{Style.RESET_ALL} owner={Fore.YELLOW}{owner_uid}{Style.RESET_ALL} inviter={Fore.YELLOW}{inviter_uid}{Style.RESET_ALL} group={Fore.BLUE}{group_id}{Style.RESET_ALL} | accept_all={accept_all_team_invite} accept_now={accept_now}")
        if accept_now and isinstance(group_id, str) and group_id:
            pkt = accept_group_invite(owner_uid, group_id, game_version, region, key, iv)
            await send_packet(pkt, 'online', chat_writer=chat_writer, online_writer=online_writer)
            print(f"{Fore.GREEN}[ONLINE:{account_id}] Invite accepted -> owner={owner_uid} inviter={inviter_uid} group={group_id}{Style.RESET_ALL}")
        elif not accept_now:
            print(f"{Fore.YELLOW}[ONLINE:{account_id}] owner={owner_uid} inviter={inviter_uid} not in admin_uids, accept_all_team_invite=False - skipped{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}[ONLINE:{account_id}] invite missing group_id{Style.RESET_ALL}")
        return

    if f2 == 5 and f4 in (6, 58) and f5:
        tag = f"{Fore.MAGENTA}[TEAM:{account_id}]{Style.RESET_ALL}"
        members_raw = f5.get(6)
        members = members_raw if isinstance(members_raw, list) else ([members_raw] if isinstance(members_raw, dict) else [])
        actual_members = len(members)

        if f4 == 56:
            owner_uid = account_id
        elif members and isinstance(members[0], dict):
            owner_uid = members[0].get(1)
        else:
            owner_uid = f5.get(1)

        if f4 == 6:
            action = "Join Team"
        elif f4 == 58:
            action = "Leader Change"
        else:
            action = f"type={f4}"

        team_chat_id = f5.get(17)
        team_code    = f5.get(11)
        mode_id      = f5.get(8)
        sub_type     = f5.get(10)
        map_id       = f5.get(7)
        slot_id      = f5.get(4)
        idc          = f5.get(29)
        group_code1  = f5.get(14)
        group_code2  = f5.get(31)
        group_code3  = f5.get(33)

        MODE_NAMES = {1: "Battle Royale", 15: "Clash Squad", 43: "Lone Wolf", 62: "Social Island", 23: "Training Ground"}
        BR_TYPE = {1: "Normal", 2: "Ranked"}
        CS_TYPE = {1: "Normal", 6: "Ranked"}
        LW_TYPE = {1: "Normal", 2: "Ranked", 5: "Normal"}
        mode_name = MODE_NAMES.get(mode_id, f"Unknown ({mode_id})")
        if mode_id == 1:
            sub_label = BR_TYPE.get(sub_type, f"type={sub_type}")
        elif mode_id == 15:
            sub_label = CS_TYPE.get(sub_type, f"type={sub_type}")
        elif mode_id == 43:
            sub_label = LW_TYPE.get(sub_type, f"type={sub_type}")
        else:
            sub_label = f"type={sub_type}"

        if mode_id == 43:
            team_size = 2
        elif slot_id == 1:
            team_size = 2
        elif slot_id == 3:
            team_size = 4
        else:
            team_size = actual_members
        SIZE_NAME = {1: "Solo", 2: "Duo", 3: "Trio", 4: "Squad"}
        size_name = "Duo" if (mode_id == 43 and f5.get(32) == 1) else SIZE_NAME.get(team_size, f"{team_size}p")

        print(f"{tag} {Fore.CYAN}TEAM INFO{Style.RESET_ALL}")
        print(f"{tag} {Fore.GREEN}action       :{Style.RESET_ALL} {Fore.CYAN}{action}{Style.RESET_ALL}")
        print(f"{tag} {Fore.GREEN}team_chat_id :{Style.RESET_ALL} {Fore.CYAN}{team_chat_id}{Style.RESET_ALL}")
        print(f"{tag} {Fore.GREEN}owner_uid    :{Style.RESET_ALL} {Fore.CYAN}{owner_uid}{Style.RESET_ALL}")
        print(f"{tag} {Fore.GREEN}team_code    :{Style.RESET_ALL} {Fore.YELLOW}{team_code}{Style.RESET_ALL}")
        print(f"{tag} {Fore.GREEN}mode         :{Style.RESET_ALL} {Fore.MAGENTA}{mode_name}{Style.RESET_ALL} (id={mode_id}, {Fore.MAGENTA}{sub_label}{Style.RESET_ALL})")
        print(f"{tag} {Fore.GREEN}map_id       :{Style.RESET_ALL} {Fore.YELLOW}{map_id}{Style.RESET_ALL}")
        print(f"{tag} {Fore.GREEN}team_size    :{Style.RESET_ALL} {Fore.YELLOW}{team_size}{Style.RESET_ALL} ({size_name}, joined={actual_members})")
        print(f"{tag} {Fore.GREEN}idc          :{Style.RESET_ALL} {Fore.YELLOW}{idc}{Style.RESET_ALL}")
        print(f"{tag} {Fore.CYAN}GROUP CODES{Style.RESET_ALL}")
        print(f"{tag} {Fore.GREEN}code[14] :{Style.RESET_ALL} {Fore.BLUE}{group_code1}{Style.RESET_ALL}")
        print(f"{tag} {Fore.GREEN}code[31] :{Style.RESET_ALL} {Fore.BLUE}{group_code2}{Style.RESET_ALL}")
        print(f"{tag} {Fore.GREEN}code[33] :{Style.RESET_ALL} {Fore.BLUE}{group_code3}{Style.RESET_ALL}")
        print(f"{tag} {Fore.CYAN}TEAM MEMBERS ({actual_members}/{team_size}){Style.RESET_ALL}")
        for idx, m in enumerate(members, 1):
            if not isinstance(m, dict):
                continue
            uid        = m.get(1)
            name       = m.get(2)
            region_m   = m.get(3, "?")
            level_m    = m.get(5, "?")
            br_rank    = m.get(10, "?")
            br_pts     = m.get(11, "?")
            cs_rank    = m.get(19, "?")
            clan_id_m  = m.get(51)
            clan_name_m = m.get(52) if isinstance(m.get(52), str) else None
            is_owner   = f" {Fore.YELLOW}[OWNER]{Style.RESET_ALL}" if uid == owner_uid else ""
            if isinstance(name, str) and len(name) % 2 == 0:
                try:
                    dn = bytes.fromhex(name).decode("utf-8")
                    if dn and dn != name:
                        name = dn
                except Exception:
                    pass
            print(f"{tag} {Fore.YELLOW}[{idx}]{Style.RESET_ALL}{is_owner}")
            print(f"{tag}   {Fore.GREEN}uid      :{Style.RESET_ALL} {Fore.CYAN}{uid}{Style.RESET_ALL}")
            print(f"{tag}   {Fore.GREEN}name     :{Style.RESET_ALL} {Fore.WHITE}{name}{Style.RESET_ALL}")
            print(f"{tag}   {Fore.GREEN}region   :{Style.RESET_ALL} {Fore.MAGENTA}{region_m}{Style.RESET_ALL}")
            print(f"{tag}   {Fore.GREEN}level    :{Style.RESET_ALL} {Fore.YELLOW}{level_m}{Style.RESET_ALL}")
            print(f"{tag}   {Fore.GREEN}BR_rank  :{Style.RESET_ALL} {Fore.YELLOW}{br_rank}{Style.RESET_ALL}")
            print(f"{tag}   {Fore.GREEN}BR_pts   :{Style.RESET_ALL} {Fore.YELLOW}{br_pts}{Style.RESET_ALL}")
            print(f"{tag}   {Fore.GREEN}CS_rank  :{Style.RESET_ALL} {Fore.YELLOW}{cs_rank}{Style.RESET_ALL}")
            print(f"{tag}   {Fore.GREEN}clan_name:{Style.RESET_ALL} {Fore.BLUE}{clan_name_m or 'None'}{Style.RESET_ALL}")
            print(f"{tag}   {Fore.GREEN}clan_id  :{Style.RESET_ALL} {Fore.BLUE}{clan_id_m or 'None'}{Style.RESET_ALL}")

        if f4 == 6 and shared is not None:
            leader_uid  = shared.get("leader_uid")
            id_map      = shared.get("account_id_map", {})
            all_real_ids   = set(id_map.values())
            leader_real_id = id_map.get(leader_uid)
            expected = len(all_real_ids) - 1

            joined_bots = sum(
                1 for m in members
                if isinstance(m, dict)
                and m.get(1) in all_real_ids
                and m.get(1) != leader_real_id
            )
            print(f"{Fore.CYAN}[ONLINE:{account_id}] Bot members in team: {joined_bots}/{expected}{Style.RESET_ALL}")
            if joined_bots >= expected and not shared["all_joined"].is_set():
                print(f"{Fore.GREEN}[ONLINE:{account_id}] All {expected} bots joined! Signaling leader...{Style.RESET_ALL}")
                shared["all_joined"].set()
        return

    parts = [f"f{k}={Fore.YELLOW}{json_data.get(k)}{Style.RESET_ALL}" for k in (2, 3, 4) if json_data.get(k) is not None]
    print(f"{Fore.RED}[ONLINE:{account_id}] Unknown 0500 event{' ' + ' '.join(parts) if parts else ''}{Style.RESET_ALL}")


async def process_0600(json_data, account_id, jwt_token, server_url, release_version, chat_writer, online_writer):
    if not isinstance(json_data, dict):
        return
    f1 = json_data.get(1)
    f2 = json_data.get(2)
    f4 = json_data.get(4)
    f5 = json_data.get(5) if isinstance(json_data.get(5), dict) else None
    if not f5:
        return
    target_uid = f5.get(1)
    if not isinstance(target_uid, int) or target_uid <= 0:
        return
    if f1 != account_id:
        return
    if f2 != 6:
        return
    if f4 == 1:
        source = f5.get(7)
        src_name = "LOBBY" if source == 22 else ("GAME FRIENDS" if source == 26 else "UNKNOWN")
        print(f"{Fore.CYAN}[ONLINE:{account_id}]{Style.RESET_ALL} {Fore.GREEN}Friend request{Style.RESET_ALL} from {Fore.BLUE}{src_name}{Style.RESET_ALL} → {Fore.YELLOW}uid={target_uid}{Style.RESET_ALL} | auto_accept={auto_accept_friend}")
        if auto_accept_friend:
            await accept_friend_request(target_uid, account_id, jwt_token, server_url, release_version)
    elif f4 == 3:
        print(f"{Fore.CYAN}[ONLINE:{account_id}]{Style.RESET_ALL} {Fore.RED}Friend removed{Style.RESET_ALL} → {Fore.YELLOW}uid={target_uid}{Style.RESET_ALL}")


async def process_0b00(json_data, account_id):
    if not isinstance(json_data, dict):
        return
    f1 = json_data.get(1)
    f2 = json_data.get(2)
    f4 = json_data.get(4)
    if f1 != account_id:
        return
    if f2 == 11 and f4 == 9:
        print(f"{Fore.CYAN}[ONLINE:{account_id}]{Style.RESET_ALL} {Fore.MAGENTA}Someone liked the bot{Style.RESET_ALL}")
        return
    parts = [f"f{k}={Fore.YELLOW}{json_data.get(k)}{Style.RESET_ALL}" for k in (2, 3, 4) if json_data.get(k) is not None]
    print(f"{Fore.RED}[ONLINE:{account_id}] Unknown 0b00 event{' ' + ' '.join(parts) if parts else ''}{Style.RESET_ALL}")


def accept_group_invite(owner_uid, group_id, game_version, region, key, iv):
    fields = {
        "1": 4,
        "2": {
            "1": int(owner_uid),
            "3": int(owner_uid),
            "4": "b\"\\x01\\x07\\t\\n\\x0b\\x12\\x19\\x1a ')\"",
            "8": 1,
            "9": {
                "1": "08F9A33B6E779711020427022222000000800003007D002FA91B08810D9B1C44467625140001040c38e848dc0e748c3f6aa04d81000000ff0b0e0702cacfa16d",
                "2": 321,
                "3": "b'\\x7fXY]\\x12\\x03\\x03L\\x02RR\\x0c\\x01\\x07\\x0bR\\x05US\\t\\n\\t\\x0c\\x04\\x03\\x00\\x06\\x03\\x04\\t\\x05\\x06\\x01\\r\\x04V\\x0cU\\x01V\\x13\\x01\\x02L|\\\\ELH\\x1a\\x03\\x1c\\x01\\x1a\\x13\\x08\\x03I\\x08W|q\\x03_kAc~\\x7fjHDqf^zt\\x0fw\\rmz\\x00z}\\r\\x10\\x01E{XjPtP}J|d~vSYutJ[~R_[[TYbE\\x0e\\x13V\\\\^M\\x1efp\\x1cuC@\\x01OgkfE\\x08BFVJ\\\\Fg\\x12K}@F\\x0bj\\x7fxXEk\\x1eC\\x00\\x0c\\x11\\x02\\x03L|qWCgB~QK@Jw\\x01Nb\\x02K~~ii\\x7fF\\x08RZ\\x05\\x12\\nOD\\x07c\\x1fRbg\\x17k\\x0bwCjYCRC|SH\\x19}\\x1b_KCx\\x0c\\x16\\nM\\x1dkbSBvCEswS\\x00ctk~\\x7fpfl\\x05zDEif\\r\\x1a\\x08I~hF\\\\gEGc\\\\fKE\\x07rtgD_Z\\x05L~z\\x7fY_\\r\\x10\\x01\\x01MQ\\x7frq\\x1cv\\x04\\x04I|\\x1aGKUkQ\\t^cgzgGb\\x03\\x07\\r\\x13\\x00Lq\\x1a\\x04\\\\ba\\x02tF\\x18\\x02_\\x05]n\\x04SF\\x1b_\\x00w\\x12w\\x1eo\\x01\\x0f\\x10\\x04LUI~PBrhs\\x02ai\\x06Bhhs\\rbFP\\x1fCI\\x07~tp\\x05\\x12\\x00\\x03LAt\\x06\\x12P\\\\J\\x7fU\\x7fB[fdKC@\\t\\x06J}\\x03EZ\\x7fNp\\x08\\x1b\\x04N\\\\FCZx__^yCPF]\\x1bgwQAVr`E\\x1c\\tdiG\\x04'",
                "4": "~\\^\\",
                "6": 12,
                "7": "b'\\x1cgPjwR\\x05\\x14\\x1d'",
                "8": str(game_version),
                "9": 3,
                "10": 1,
                "11": "b'\\x03bbSQ6/nmEPfGAtV2KyoVlS7sx/7cAiIKre/M7Czc4CEaJINElctqfPSSjinULgPV1HU2kqxQ1e1ouLlVeOROgQUtzb5vaxFcPTh8HAcpC09us78pfa4RfRD2o2dOa/4F12Gq0yoN2kFEtCeorik/ekoFaJeFKe4BG8xeo89BB85UX4jCSzWtYvL3SCKTknJWlrsV12bYdv47BFSf/P3ViTVSQ+FFlcZHemFvC1vApoBY55XFLuZ5sE10Cnhc4BDyoRPxh3aAyUqbzV3xWGZTfiAnT2Kq6pIxPpXQjvVBoorKZZh/lFmVlu/grZIH/smIvVOS2F5raSznzMsZZbnuDqfvPAh28+YXFLWhVA2SSgpIuFGBayaQvSJfkP36cDpu5zJe4FvNBtjleDIPwyrZmt9waLpKmSarfdIJaoPyAEXERWc29j3iDtOWJ9GtACXOFG7aRZbSN7RI2DLZvTG3FeY2ZizAPGUHpUMc4ymMlAzLGSYFp8oro4eYfChXjjlEaCi4FnmCkO3a3iXB45FTxXR+nxU0RErieOiFb6DYWUn4QBWtR5I7g7GXQ/hcN/K14h7o6reiZtEF/BZfNAHfqrpFr3MfLslhd/lC+zvAQq2wgUi7YOuDxanPfFVmvYPX/7f7uNrWzJsFz+A+KkGmWZ44WWKH0KSQXe1GKSJyB1QqkRa6kCbsR50aCL/wOKchH6g='"
            },
            "10": str(group_id),
            "11": [
                {
                    "1": "IDC1",
                    "2": 46,
                    "3": str(region)
                },
                {
                    "1": "IDC2",
                    "2": 61,
                    "3": str(region)
                },
                {
                    "1": "IDC3",
                    "2": 89,
                    "3": str(region)
                }
            ],
            "13": "en",
            "16": "b'7OR\\x19U'",
            "20": [
                {
                    "1": 3,
                    "2": 394
                },
                {
                    "1": 4,
                    "2": 391
                },
                {
                    "1": 5,
                    "2": 192
                },
                {
                    "1": 29,
                    "2": 204
                },
                {
                    "1": 22,
                    "2": 120
                },
                {
                    "1": 14,
                    "2": 175
                },
                {
                    "1": 21
                }
            ],
            "23": "a_6534489873065906362",
            "24": "https://dl-sg-production.freefiremobile.com/D5A73B5E05EC88BB7181_7104104913_107_1767710870_0",
            "27": {
                "1": 2,
                "2": 4
            }
        }
    }

    return create_packet(encode_protobuf(fields), '0524', key, iv)


def decode_packet(data):
    def _varint(data, offset):
        result, shift = 0, 0
        while offset < len(data):
            b = data[offset]; offset += 1
            result |= (b & 0x7F) << shift
            if not (b & 0x80):
                return result, offset
            shift += 7
            if shift > 70:
                return None, offset
        return None, offset

    def _printable(raw):
        try:
            s = raw.decode('utf-8')
        except:
            return False
        if not s:
            return False
        return sum(1 for c in s if c.isprintable() or c in '\n\r\t') / len(s) >= 0.9

    def _parse(data, depth=0):
        if not data or depth > 20:
            return None, 0
        result = {}
        offset = 0
        n = len(data)
        while offset < n:
            try:
                key, offset = _varint(data, offset)
                if key is None or key == 0:
                    return None, 0
                field, wire = key >> 3, key & 7
                if field == 0:
                    return None, 0
                if wire == 0:
                    val, offset = _varint(data, offset)
                    if val is None:
                        return None, 0
                elif wire == 1:
                    if offset + 8 > n:
                        return None, 0
                    val = struct.unpack('<Q', data[offset:offset+8])[0]
                    offset += 8
                elif wire == 2:
                    length, offset = _varint(data, offset)
                    if length is None or offset + length > n:
                        return None, 0
                    raw = data[offset:offset+length]
                    offset += length
                    if not raw:
                        val = ""
                    elif _printable(raw):
                        val = raw.decode('utf-8', errors='replace')
                    else:
                        nested, consumed = _parse(raw, depth+1)
                        val = nested if nested and consumed == len(raw) else raw.hex()
                elif wire == 5:
                    if offset + 4 > n:
                        return None, 0
                    val = struct.unpack('<I', data[offset:offset+4])[0]
                    offset += 4
                else:
                    return None, 0
                if field in result:
                    if not isinstance(result[field], list):
                        result[field] = [result[field]]
                    result[field].append(val)
                else:
                    result[field] = val
            except:
                return None, 0
        return (result, offset) if offset == n else (None, 0)

    try:
        data = bytes.fromhex(data.replace(" ", "")) if isinstance(data, str) else data
        if not data:
            return None
        if len(data) > 5:
            declared = int.from_bytes(data[2:5], 'big')
            if declared == len(data) - 5:
                data = data[5:]
        result, _ = _parse(data)
        return result
    except:
        return None


def create_packet(Pk, N, K, V):
    Pk = bytes.fromhex(Pk) if isinstance(Pk, str) else bytes(Pk)
    N  = bytes.fromhex(N)  if isinstance(N, str)  else bytes(N)
    K  = bytes.fromhex(K)  if isinstance(K, str) else K
    V  = bytes.fromhex(V)  if isinstance(V, str) else V
    ct = AES.new(K, AES.MODE_CBC, V).encrypt(pad(Pk, 16))
    return N + len(ct).to_bytes(4, 'big') + ct


def fix_num(x):
    s = str(x)
    if len(s) < 4:
        return s
    parts = [s[i:i+3] for i in range(0, len(s), 3)]
    return "🗿".join(parts)


async def _heartbeat(writer, tag, interval=10):
    try:
        while True:
            await asyncio.sleep(interval)
            if writer is None or writer.is_closing():
                break
            try:
                writer.write(bytes.fromhex("0219"))
                await writer.drain()
                print(f"{Fore.BLUE}[{tag}] heartbeat sent: 0219{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}[{tag}] heartbeat error: {e}{Style.RESET_ALL}")
                break
    except asyncio.CancelledError:
        pass


def build_auth_packet(account_id, jwt_token, timestamp, key, iv, typee):
    ct = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(jwt_token.encode(), AES.block_size))
    header = bytes.fromhex('7724') + int(account_id).to_bytes(8, 'big') + int(timestamp).to_bytes(4, 'big')
    if typee == 'online':
        header += b'\x00\x00\x00\x00'
    header += len(ct).to_bytes(4, 'big')
    return (header + ct).hex()


async def send_packet(packet, packet_type, chat_writer=None, online_writer=None):
    if packet_type == 'chat':
        if chat_writer is None or chat_writer.is_closing():
            print(f"{Fore.RED}[PACKET] chat_writer not ready{Style.RESET_ALL}")
            return None
        try:
            chat_writer.write(packet)
            await chat_writer.drain()
            print(f"{Fore.GREEN}[PACKET] chat sent {len(packet)}B{Style.RESET_ALL} {Fore.CYAN}{packet.hex()}{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}[PACKET] chat error: {e}{Style.RESET_ALL}")
            return None
    elif packet_type == 'online':
        if online_writer is None or online_writer.is_closing():
            print(f"{Fore.RED}[PACKET] online_writer not ready{Style.RESET_ALL}")
            return None
        try:
            online_writer.write(packet)
            await online_writer.drain()
            print(f"{Fore.GREEN}[PACKET] online sent {len(packet)}B{Style.RESET_ALL} {Fore.CYAN}{packet.hex()}{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}[PACKET] online error: {e}{Style.RESET_ALL}")
            return None
    else:
        print(f"{Fore.RED}[PACKET] unknown type: {packet_type}{Style.RESET_ALL}")
        return None


async def tcp_chat(ip, port, auth_packet, key, iv, ready_event,
                   account_id, region, game_version, release_version,
                   server_url, jwt_token, writers):
    while True:
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            writers['chat'] = writer

            print(f"{Fore.GREEN}[CHAT:{account_id}] Connected{Style.RESET_ALL}")
            writer.write(auth_packet)
            await writer.drain()
            if not ready_event.is_set():
                ready_event.set()

            hb_task = asyncio.create_task(_heartbeat(writer, f"CHAT:{account_id}"))

            while True:
                try:
                    header = await reader.readexactly(5)
                    length = int.from_bytes(header[1:5], 'big')
                    body   = await reader.readexactly(length) if length else b''
                except asyncio.IncompleteReadError:
                    print(f"{Fore.RED}[CHAT:{account_id}] Disconnected{Style.RESET_ALL}")
                    break
                data    = header + body
                hex_str = data.hex()
                print(f"{Fore.CYAN}[CHAT:{account_id}] received:{Style.RESET_ALL} {hex_str}")

                decoded = decode_packet(data)
                if decoded:
                    print(f"{Fore.YELLOW}[CHAT:{account_id}] decoded: {json.dumps(decoded, indent=2, default=str)}{Style.RESET_ALL}")

                if hex_str.startswith("1200") and decoded:
                    try:
                        f5 = decoded.get(5)
                        if not isinstance(f5, dict):
                            continue

                        sender_uid = f5.get(1)
                        chat_id    = f5.get(2)
                        chat_type  = f5.get(3)
                        message    = f5.get(4, "")
                        key_msg    = f5.get(8, "")

                        f9          = f5.get(9) if isinstance(f5.get(9), dict) else {}
                        sender_name = f9.get(1, "Unknown")

                        if not isinstance(sender_uid, int) or sender_uid <= 0:
                            continue
                        if sender_uid == account_id:
                            continue

                        msg_text = message.strip() if isinstance(message, str) else ""
                        key_text = (key_msg.decode("utf-8", errors="ignore").strip()
                                    if isinstance(key_msg, bytes) else
                                    key_msg.strip() if isinstance(key_msg, str) else "")

                        if msg_text or key_text:
                            reply_id   = sender_uid if chat_type == 2 else chat_id
                            reply_text = "[B][C][FF0000]IM Zesty TCP BOT! TG, TT, YT: @zestyji"
                            pkt = send_chat(sender_uid, reply_id, chat_type, reply_text,
                                            None, key, iv, account_id)
                            await send_packet(pkt, 'chat',
                                              chat_writer=writers.get('chat'),
                                              online_writer=writers.get('online'))

                            if msg_text.lower().startswith("/cs"):
                                pkt = create_team_cs_rank(region, game_version, key, iv)
                                await send_packet(pkt, 'online',
                                                  chat_writer=writers.get('chat'),
                                                  online_writer=writers.get('online'))

                            if msg_text.lower().startswith("/st"):
                                pkt = start_game(account_id, key, iv)
                                await send_packet(pkt, 'online',
                                                  chat_writer=writers.get('chat'),
                                                  online_writer=writers.get('online'))

                            if msg_text.lower().startswith("/br"):
                                pkt = create_team_br_rank(region, game_version, key, iv)
                                await send_packet(pkt, 'online',
                                                  chat_writer=writers.get('chat'),
                                                  online_writer=writers.get('online'))

                            if msg_text.lower().startswith("/inv"):
                                parts = msg_text.strip().split()
                                target_uid = int(parts[1]) if len(parts) >= 2 else sender_uid
                                pkt = invite_player_in_team(target_uid, key, iv)
                                await send_packet(pkt, 'online',
                                                  chat_writer=writers.get('chat'),
                                                  online_writer=writers.get('online'))

                            if msg_text.lower().startswith("/lw"):
                                pkt = start_solo_lw(account_id, region, game_version, key, iv)
                                await send_packet(pkt, 'online',
                                                  chat_writer=writers.get('chat'),
                                                  online_writer=writers.get('online'))

                            if msg_text.lower().startswith("/exit"):
                                pkt = exit_game(key, iv)
                                await send_packet(pkt, 'online',
                                                  chat_writer=writers.get('chat'),
                                                  online_writer=writers.get('online'))

                    except Exception as e:
                        print(f"{Fore.RED}[CHAT:{account_id}] handler error: {e}{Style.RESET_ALL}")

            hb_task.cancel()
            try:
                await hb_task
            except asyncio.CancelledError:
                pass

        except Exception as e:
            print(f"{Fore.RED}[CHAT:{account_id}] ERROR: {e}{Style.RESET_ALL}")
            writers['chat'] = None
            await asyncio.sleep(1)


async def tcp_online(ip, port, auth_packet, key, iv,
                     account_id, region, game_version, release_version,
                     server_url, jwt_token, stronghold_raw, writers, shared=None):
    cycle_done = None
    if shared is not None:
        cycle_done = shared["cycle_done"].setdefault(account_id, asyncio.Event())

    after_match = False          # match এর পর reconnect চলছে কিনা

    while True:
        writer = None
        hb_task = None
        try:
            # connect এ timeout, যাতে কখনো আটকে না থাকে
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, int(port)), timeout=5
            )
            writers['online'] = writer
            after_match = False

            print(f"{Fore.GREEN}[ONLINE:{account_id}] Connected{Style.RESET_ALL}")
            writer.write(auth_packet)
            await writer.drain()

            hb_task = asyncio.create_task(_heartbeat(writer, f"ONLINE:{account_id}"))

            if cycle_done is not None:
                cycle_done.set()

            while True:
                try:
                    header = await reader.readexactly(5)
                    length = int.from_bytes(header[1:5], 'big')
                    body   = await reader.readexactly(length) if length else b''
                except asyncio.IncompleteReadError:
                    print(f"{Fore.RED}[ONLINE:{account_id}] Disconnected{Style.RESET_ALL}")
                    break
                data = header + body
                print(f"{Fore.MAGENTA}[ONLINE:{account_id}] received:{Style.RESET_ALL} {data.hex()}")

                decoded = decode_packet(data)
                if decoded:
                    print(f"{Fore.YELLOW}[ONLINE:{account_id}] decoded: {json.dumps(decoded, indent=2, default=str)}{Style.RESET_ALL}")

                cw = writers.get('chat')
                ow = writers.get('online')

                if data.startswith(bytes.fromhex("0600")):
                    await process_0600(decoded, account_id, jwt_token, server_url,
                                       release_version, cw, ow)

                if data.startswith(bytes.fromhex("0500")):
                    await process_0500(decoded, account_id, game_version, region,
                                       key, iv, cw, ow, shared)

                if data.startswith(bytes.fromhex("0b00")):
                    await process_0b00(decoded, account_id)

                if data.startswith(bytes.fromhex("0300")):
                    is_match = (isinstance(decoded, dict)
                                and decoded.get(4) == 5
                                and isinstance(decoded.get(5), dict))

                    if not is_match:
                        await process_0300(decoded, account_id, region,
                                           game_version, stronghold_raw)
                        continue

                    # ---------- MATCH FOUND ----------
                    loop = asyncio.get_running_loop()
                    t0 = loop.time()

                    if cycle_done is not None:
                        cycle_done.clear()

                    # 1) আগে tcp_online close (abort = সাথে সাথে, কোনো wait নেই)
                    print(f"{Fore.YELLOW}[ONLINE:{account_id}] 0300 match -> closing online TCP{Style.RESET_ALL}")
                    writers['online'] = None
                    if hb_task:
                        hb_task.cancel()
                    try:
                        writer.transport.abort()
                    except Exception:
                        try:
                            writer.close()
                        except Exception:
                            pass

                    # 2) process_0300 call (UDP match background task বানায়)
                    t_call = loop.time()
                    try:
                        await asyncio.wait_for(
                            process_0300(decoded, account_id, region,
                                         game_version, stronghold_raw),
                            timeout=2
                        )
                    except Exception as e:
                        print(f"{Fore.RED}[ONLINE:{account_id}] process_0300 error: {e}{Style.RESET_ALL}")

                    # 3) process_0300 call থেকে ঠিক 3 সেকেন্ড পর reconnect
                    left = 3.0 - (loop.time() - t_call)
                    if left > 0:
                        await asyncio.sleep(left)

                    after_match = True
                    print(f"{Fore.CYAN}[ONLINE:{account_id}] 3s done -> reconnecting online TCP{Style.RESET_ALL}")
                    break      # সোজা উপরে গিয়ে reconnect

        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"{Fore.RED}[ONLINE:{account_id}] ERROR: {e}{Style.RESET_ALL}")
            writers['online'] = None
            # match এর পরের reconnect fail করলে দ্রুত retry
            await asyncio.sleep(0.3 if after_match else 1)
        finally:
            if hb_task:
                hb_task.cancel()
            if writer is not None:
                try:
                    writer.transport.abort()
                except Exception:
                    pass


def decode_protobuf(data, raw_fields=None):
    if not isinstance(data, (bytes, bytearray)):
        return {}
    if raw_fields is None:
        raw_fields = ()
    result = {}
    pos = 0
    n = len(data)
    try:
        while pos < n:
            tag = 0; shift = 0; vb = 0
            while pos < n:
                b = data[pos]; pos += 1; vb += 1
                tag |= (b & 0x7F) << shift; shift += 7
                if not (b & 0x80): break
                if vb >= 10: return result
            else:
                return result
            field_num = tag >> 3; wire = tag & 0x07
            if field_num == 0: break
            if wire == 0:
                val = 0; shift = 0; vb = 0
                while pos < n:
                    b = data[pos]; pos += 1; vb += 1
                    val |= (b & 0x7F) << shift; shift += 7
                    if not (b & 0x80): break
                    if vb >= 10: return result
                else:
                    return result
                value = val
            elif wire == 1:
                if pos + 8 > n: return result
                raw8 = data[pos:pos+8]; pos += 8
                f = struct.unpack('<d', raw8)[0]
                value = struct.unpack('<Q', raw8)[0] if (f != f or abs(f) == float('inf')) else f
            elif wire == 2:
                ln = 0; shift = 0; vb = 0
                while pos < n:
                    b = data[pos]; pos += 1; vb += 1
                    ln |= (b & 0x7F) << shift; shift += 7
                    if not (b & 0x80): break
                    if vb >= 10: return result
                else:
                    return result
                if pos + ln > n: return result
                raw = bytes(data[pos:pos+ln]); pos += ln
                if field_num in raw_fields:
                    value = raw
                elif ln == 0:
                    value = ""
                else:
                    nested = decode_protobuf(raw, raw_fields) if len(raw) >= 4 else {}
                    value = raw
                    if nested:
                        enc = bytearray(); enc_ok = True
                        enc_stack = []
                        for ek, ev in nested.items():
                            enc_stack.append((int(ek), ev))
                        while enc_stack:
                            if not enc_ok: break
                            ek, ev = enc_stack.pop(0)
                            evs = ev if isinstance(ev, list) else [ev]
                            for item in evs:
                                if isinstance(item, bool): item = int(item)
                                if isinstance(item, int):
                                    tv = (ek << 3) | 0
                                    if tv < 0: tv &= 0xFFFFFFFFFFFFFFFF
                                    while True:
                                        tb = tv & 0x7F; tv >>= 7
                                        enc.append(tb | (0x80 if tv else 0))
                                        if not tv: break
                                    uv = item
                                    if uv < 0: uv &= 0xFFFFFFFFFFFFFFFF
                                    while True:
                                        ub = uv & 0x7F; uv >>= 7
                                        enc.append(ub | (0x80 if uv else 0))
                                        if not uv: break
                                elif isinstance(item, str):
                                    bb = item.encode('utf-8')
                                    tv = (ek << 3) | 2
                                    while True:
                                        tb = tv & 0x7F; tv >>= 7
                                        enc.append(tb | (0x80 if tv else 0))
                                        if not tv: break
                                    lv = len(bb)
                                    while True:
                                        lb = lv & 0x7F; lv >>= 7
                                        enc.append(lb | (0x80 if lv else 0))
                                        if not lv: break
                                    enc.extend(bb)
                                elif isinstance(item, (bytes, bytearray)):
                                    tv = (ek << 3) | 2
                                    while True:
                                        tb = tv & 0x7F; tv >>= 7
                                        enc.append(tb | (0x80 if tv else 0))
                                        if not tv: break
                                    lv = len(item)
                                    while True:
                                        lb = lv & 0x7F; lv >>= 7
                                        enc.append(lb | (0x80 if lv else 0))
                                        if not lv: break
                                    enc.extend(item)
                                elif isinstance(item, dict):
                                    sub = bytearray(); sub_ok = True
                                    sub_stack = []
                                    for sk, sv in item.items():
                                        sub_stack.append((int(sk), sv))
                                    while sub_stack:
                                        if not sub_ok: break
                                        sk, sv = sub_stack.pop(0)
                                        svs = sv if isinstance(sv, list) else [sv]
                                        for si in svs:
                                            if isinstance(si, bool): si = int(si)
                                            if isinstance(si, int):
                                                tv = (sk << 3) | 0
                                                while True:
                                                    tb = tv & 0x7F; tv >>= 7
                                                    sub.append(tb | (0x80 if tv else 0))
                                                    if not tv: break
                                                uv = si
                                                if uv < 0: uv &= 0xFFFFFFFFFFFFFFFF
                                                while True:
                                                    ub = uv & 0x7F; uv >>= 7
                                                    sub.append(ub | (0x80 if uv else 0))
                                                    if not uv: break
                                            elif isinstance(si, str):
                                                bb = si.encode('utf-8')
                                                tv = (sk << 3) | 2
                                                while True:
                                                    tb = tv & 0x7F; tv >>= 7
                                                    sub.append(tb | (0x80 if tv else 0))
                                                    if not tv: break
                                                lv = len(bb)
                                                while True:
                                                    lb = lv & 0x7F; lv >>= 7
                                                    sub.append(lb | (0x80 if lv else 0))
                                                    if not lv: break
                                                sub.extend(bb)
                                            elif isinstance(si, (bytes, bytearray)):
                                                tv = (sk << 3) | 2
                                                while True:
                                                    tb = tv & 0x7F; tv >>= 7
                                                    sub.append(tb | (0x80 if tv else 0))
                                                    if not tv: break
                                                lv = len(si)
                                                while True:
                                                    lb = lv & 0x7F; lv >>= 7
                                                    sub.append(lb | (0x80 if lv else 0))
                                                    if not lv: break
                                                sub.extend(si)
                                            else:
                                                sub_ok = False; break
                                        if not sub_ok: break
                                    if not sub_ok:
                                        enc_ok = False; break
                                    tv = (ek << 3) | 2
                                    while True:
                                        tb = tv & 0x7F; tv >>= 7
                                        enc.append(tb | (0x80 if tv else 0))
                                        if not tv: break
                                    lv = len(sub)
                                    while True:
                                        lb = lv & 0x7F; lv >>= 7
                                        enc.append(lb | (0x80 if lv else 0))
                                        if not lv: break
                                    enc.extend(sub)
                                else:
                                    enc_ok = False; break
                            if not enc_ok: break
                        if enc_ok and bytes(enc) == raw:
                            value = nested
                        else:
                            try:
                                s = raw.decode('utf-8')
                                ok = all(ord(c) >= 0x80 or 0x20 <= ord(c) <= 0x7E or c in '\t\n\r' for c in s)
                                value = s if ok else raw
                            except Exception:
                                value = raw
                    else:
                        try:
                            s = raw.decode('utf-8')
                            ok = all(ord(c) >= 0x80 or 0x20 <= ord(c) <= 0x7E or c in '\t\n\r' for c in s)
                            value = s if ok else raw
                        except Exception:
                            value = raw
            elif wire == 5:
                if pos + 4 > n: return result
                raw4 = data[pos:pos+4]; pos += 4
                f = struct.unpack('<f', raw4)[0]
                value = struct.unpack('<I', raw4)[0] if (f != f or abs(f) == float('inf')) else f
            else:
                break
            if field_num in result:
                if isinstance(result[field_num], list):
                    result[field_num].append(value)
                else:
                    result[field_num] = [result[field_num], value]
            else:
                result[field_num] = value
    except RecursionError:
        return {}
    except Exception:
        return result
    return result


def encode_protobuf(data):
    if not isinstance(data, dict):
        return b""
    out = bytearray()
    try:
        for k, v in data.items():
            f = int(k)
            items = v if isinstance(v, list) else [v]
            for item in items:
                if isinstance(item, str) and len(item) >= 3 and item[0] == 'b' and item[1] in ("'", '"') and item[-1] == item[1]:
                    try:
                        _tv = ast.literal_eval(item)
                        if isinstance(_tv, (bytes, bytearray)):
                            item = bytes(_tv)
                    except Exception:
                        pass
                if isinstance(item, bool):
                    item = int(item)
                if isinstance(item, int):
                    tv = (f << 3) | 0
                    if tv < 0:
                        tv &= 0xFFFFFFFFFFFFFFFF
                    while True:
                        tb = tv & 0x7F
                        tv >>= 7
                        out.append(tb | (0x80 if tv else 0))
                        if not tv:
                            break
                    uv = item
                    if uv < 0:
                        uv &= 0xFFFFFFFFFFFFFFFF
                    while True:
                        ub = uv & 0x7F
                        uv >>= 7
                        out.append(ub | (0x80 if uv else 0))
                        if not uv:
                            break
                elif isinstance(item, float):
                    tv = (f << 3) | 5
                    while True:
                        tb = tv & 0x7F
                        tv >>= 7
                        out.append(tb | (0x80 if tv else 0))
                        if not tv:
                            break
                    out.extend(struct.pack('<f', item))
                elif isinstance(item, str):
                    bb = item.encode('utf-8')
                    tv = (f << 3) | 2
                    while True:
                        tb = tv & 0x7F
                        tv >>= 7
                        out.append(tb | (0x80 if tv else 0))
                        if not tv:
                            break
                    lv = len(bb)
                    while True:
                        lb = lv & 0x7F
                        lv >>= 7
                        out.append(lb | (0x80 if lv else 0))
                        if not lv:
                            break
                    out.extend(bb)
                elif isinstance(item, (bytes, bytearray)):
                    tv = (f << 3) | 2
                    while True:
                        tb = tv & 0x7F
                        tv >>= 7
                        out.append(tb | (0x80 if tv else 0))
                        if not tv:
                            break
                    lv = len(item)
                    while True:
                        lb = lv & 0x7F
                        lv >>= 7
                        out.append(lb | (0x80 if lv else 0))
                        if not lv:
                            break
                    out.extend(item)
                elif isinstance(item, dict):
                    sub = bytearray()
                    for sk, sv in item.items():
                        sf = int(sk)
                        svs = sv if isinstance(sv, list) else [sv]
                        for si in svs:
                            if isinstance(si, str) and len(si) >= 3 and si[0] == 'b' and si[1] in ("'", '"') and si[-1] == si[1]:
                                try:
                                    _tv = ast.literal_eval(si)
                                    if isinstance(_tv, (bytes, bytearray)):
                                        si = bytes(_tv)
                                except Exception:
                                    pass
                            if isinstance(si, bool):
                                si = int(si)
                            if isinstance(si, int):
                                tv = (sf << 3) | 0
                                if tv < 0:
                                    tv &= 0xFFFFFFFFFFFFFFFF
                                while True:
                                    tb = tv & 0x7F
                                    tv >>= 7
                                    sub.append(tb | (0x80 if tv else 0))
                                    if not tv:
                                        break
                                uv = si
                                if uv < 0:
                                    uv &= 0xFFFFFFFFFFFFFFFF
                                while True:
                                    ub = uv & 0x7F
                                    uv >>= 7
                                    sub.append(ub | (0x80 if uv else 0))
                                    if not uv:
                                        break
                            elif isinstance(si, float):
                                tv = (sf << 3) | 5
                                while True:
                                    tb = tv & 0x7F
                                    tv >>= 7
                                    sub.append(tb | (0x80 if tv else 0))
                                    if not tv:
                                        break
                                sub.extend(struct.pack('<f', si))
                            elif isinstance(si, str):
                                bb = si.encode('utf-8')
                                tv = (sf << 3) | 2
                                while True:
                                    tb = tv & 0x7F
                                    tv >>= 7
                                    sub.append(tb | (0x80 if tv else 0))
                                    if not tv:
                                        break
                                lv = len(bb)
                                while True:
                                    lb = lv & 0x7F
                                    lv >>= 7
                                    sub.append(lb | (0x80 if lv else 0))
                                    if not lv:
                                        break
                                sub.extend(bb)
                            elif isinstance(si, (bytes, bytearray)):
                                tv = (sf << 3) | 2
                                while True:
                                    tb = tv & 0x7F
                                    tv >>= 7
                                    sub.append(tb | (0x80 if tv else 0))
                                    if not tv:
                                        break
                                lv = len(si)
                                while True:
                                    lb = lv & 0x7F
                                    lv >>= 7
                                    sub.append(lb | (0x80 if lv else 0))
                                    if not lv:
                                        break
                                sub.extend(si)
                            elif isinstance(si, dict):
                                subsub = encode_protobuf(si)
                                tv = (sf << 3) | 2
                                while True:
                                    tb = tv & 0x7F
                                    tv >>= 7
                                    sub.append(tb | (0x80 if tv else 0))
                                    if not tv:
                                        break
                                lv = len(subsub)
                                while True:
                                    lb = lv & 0x7F
                                    lv >>= 7
                                    sub.append(lb | (0x80 if lv else 0))
                                    if not lv:
                                        break
                                sub.extend(subsub)
                    tv = (f << 3) | 2
                    while True:
                        tb = tv & 0x7F
                        tv >>= 7
                        out.append(tb | (0x80 if tv else 0))
                        if not tv:
                            break
                    lv = len(sub)
                    while True:
                        lb = lv & 0x7F
                        lv >>= 7
                        out.append(lb | (0x80 if lv else 0))
                        if not lv:
                            break
                    out.extend(sub)
    except Exception:
        return bytes(out)
    return bytes(out)


def encrypt_aes(data):
    return AES.new(aes_key, AES.MODE_CBC, aes_iv).encrypt(pad(data, 16))


async def update():
    try:
        game_version = '1.132.1' #play_scraper("com.dts.freefireth").get('version')
        print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} play_version: {Fore.YELLOW}{game_version}{Style.RESET_ALL}")

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        url = f'{version_url}/live/ver.php?version={game_version}&lang=en&device=android&channel=android&appsttore=googleplay&region=BD&whitelist_version=1.3.0&whitelist_sp_version=1.0.0&device_name=google%20G011A&device_CPU=ARMv7%20VFPv3%20NEON%20VMH&device_GPU=Adreno%20(TM)%20640&device_mem=1993'
        
        headers = {
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "*/*",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1",
        }

        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, headers=headers, ssl=ssl_context) as response:
                text_data = await response.text()
                json_data = json.loads(text_data)

                release_version = json_data.get('latest_release_version', None)
                login_url = json_data.get('server_url', None)
                game_version = json_data.get('remote_version', game_version)

                gop_url_raw = json_data.get('gop_url', '')
                gop_urls = [u.strip() for u in gop_url_raw.split(';') if u.strip()]
                gop_url_1 = gop_urls[0] if len(gop_urls) > 0 else "https://ffmconnect.ppmainecoonghj.com"
                gop_url_2 = gop_urls[1] if len(gop_urls) > 1 else "https://ffmmsdk.ppmainecoonghj.com"

                vercfg_sign = json_data.get('vercfg_sign', None)

                cdn_url = json_data.get('cdn_url', '')
                abhotupdate_cdn_url = json_data.get('abhotupdate_cdn_url', '')
                field_106 = f'{cdn_url}|{abhotupdate_cdn_url}|ac2c27398b1d5d95a4b6b6e04fa94066'

                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} game_version: {Fore.GREEN}{game_version}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} release_version: {Fore.GREEN}{release_version}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} login_url: {Fore.MAGENTA}{login_url}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} gop_url_1: {Fore.MAGENTA}{gop_url_1}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} gop_url_2: {Fore.MAGENTA}{gop_url_2}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} vercfg_sign: {Fore.YELLOW}{vercfg_sign}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[UPDATE]{Style.RESET_ALL} field_106: {Fore.BLUE}{field_106}{Style.RESET_ALL}")

                return game_version, release_version, login_url, gop_url_1, gop_url_2, vercfg_sign, field_106

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[UPDATE] TimeoutError: Request timed out{Style.RESET_ALL}")
        return None, None, None, None, None, None, None 
    except Exception as e:
        print(f"{Fore.RED}[UPDATE] Exception: {e}{Style.RESET_ALL}")
        return None, None, None, None, None, None, None 


async def token_grant(uid, password, gop_url, game_version):
    try:
        gop_url = gop_url.rstrip("/")
        url  = f"{gop_url}/api/v2/oauth/guest/token:grant"
        host = gop_url.replace("https://", "").replace("http://", "").split("/")[0]
        ua_ver = game_version

        data = {
            "uid": int(uid),
            "password": str(password),
            "client_id": 100067,
            "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
            "client_type": 2,
            "response_type": "token"
        }

        headers = {
            "User-Agent": f"GarenaMSDK/4.0.42(SM-E135F ;Android 14;en;GB;app {ua_ver} 2019118332;)",
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json",
            "Cookie": "datadome=r_6Nar6zkzjU9DZ80_BcBzTGD1sLITCVeLbgwXdYLmz9SW~xsbeOJvtqxJvnAYLj9nub2EaOljgQZs5fCIyz_~Ys1xo1tiPPm05gkNHZuAEnAc9PI~N9NV6XN9TKPyAy",
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, json=data, ssl=ssl_context) as response:
                text = await response.text()

                if response.status != 200:
                    print(f"{Fore.RED}[TOKEN GRANT] Status: {response.status} | {text}{Style.RESET_ALL}")
                    return None, None, None

                json_data = json.loads(text)
                if json_data.get("code") != 0:
                    print(f"{Fore.RED}[TOKEN GRANT] Error: {json_data.get('error')}{Style.RESET_ALL}")
                    return None, None, None

                d = json_data.get("data", {})
                access_token = d.get("access_token")
                open_id      = d.get("open_id")
                platform     = d.get("platform")

                print(f"{Fore.CYAN}[TOKEN GRANT]{Style.RESET_ALL} access_token: {Fore.GREEN}{access_token}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[TOKEN GRANT]{Style.RESET_ALL} open_id: {Fore.GREEN}{open_id}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[TOKEN GRANT]{Style.RESET_ALL} platform: {Fore.GREEN}{platform}{Style.RESET_ALL}")

                return access_token, open_id, platform

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[TOKEN GRANT] TimeoutError{Style.RESET_ALL}")
        return None, None, None
    except Exception as e:
        print(f"{Fore.RED}[TOKEN GRANT] Exception: {e}{Style.RESET_ALL}")
        return None, None, None


def load_accounts(path="accounts.json"):
    try:
        if not os.path.exists(path):
            print(f"{Fore.RED}[LOAD] File not found: {path}{Style.RESET_ALL}")
            return []
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            data = [data]
        accounts = []
        for item in data:
            uid      = item.get("uid")
            password = item.get("password")
            if uid and password:
                accounts.append((int(uid), str(password)))
            else:
                print(f"{Fore.YELLOW}[LOAD] uid/password missing in one entry — skipped{Style.RESET_ALL}")
        print(f"{Fore.GREEN}[LOAD] Loaded {len(accounts)} account(s){Style.RESET_ALL}")
        return accounts
    except Exception as e:
        print(f"{Fore.RED}[LOAD] Error: {e}{Style.RESET_ALL}")
        return []


async def get_payload(access_token, open_id, platform, version, field_106, vercfg_sign):
    device_id = f"Google|{uuid.uuid4()}"

    base = {
        "3":   str(datetime.now())[:-7],
        "4":   "free fire",
        "5":   1,
        "7":   str(version),
        "8":   "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)",
        "9":   "Handheld",
        "10":  "Stay Home-Teletalk",
        "11":  "WIFI",
        "12":  1672,
        "13":  750,
        "14":  "338",
        "15":  "ARMv7 VFPv3 NEON | 2002 | 8",
        "16":  3702,
        "17":  "Mali-G52",
        "18":  "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8",
        "19":  device_id,
        "20":  "103.31.178.214",
        "21":  "en",
        "22":  str(open_id),
        "23":  str(platform),
        "24":  "Handheld",
        "25":  "samsung SM-E135F",
        "26":  "BD",
        "29":  str(access_token),
        "30":  1,
        "41":  "Stay Home-Teletalk",
        "42":  "WIFI",
        "57":  "7428b253defc164018c604a1ebbfebdf",
        "60":  52037,
        "61":  18051,
        "62":  3723,
        "63":  3,
        "64":  18179,
        "65":  52037,
        "66":  18179,
        "67":  52037,
        "73":  2,
        "74":  "/data/app/~~f9xTnTWXrGkeZB1JS0QkEA==/com.dts.freefireth-6nRjKl7PemImz8FAA9VXVw==/lib/arm",
        "76":  1,
        "77":  "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~f9xTnTWXrGkeZB1JS0QkEA==/com.dts.freefireth-6nRjKl7PemImz8FAA9VXVw==/base.apk",
        "78":  3,
        "79":  1,
        "81":  "32",
        "83":  "2019121229",
        "85":  3,
        "86":  "OpenGLES2",
        "87":  8191,
        "88":  int(platform),
        "92":  16616,
        "93":  "android",
        "94":  "KqsHTykiTnBCQxxTsXMOs+ifvZqUqPvJMPvqqsJmo78GiUGYGGLj53qBNujYzYqpgnKwsKBv5J7JA5kJjidiUXMQo8ZKaRrpt0ZZSAMQ3V3Qll/S",
        "95":  111207,
        "96":  '{"cur_rate":null,"support_etc2":false}',
        "97":  1,
        "99":  str(platform),
        "100": str(platform),
        "102": "b'K\\x00EC\\x05\\r\\n\\x013'",
        "104": 21000,
        "105": 1,
        "106": field_106,
        "107": "1.7808b26c4b1c200c",
    }

    major = dict(base)
    major["99"] = str(platform)

    login_data = dict(base)
    login_data["90"]  = "P\u0101bna"
    login_data["91"]  = "E"
    login_data["99"]  = "0"
    login_data["103"] = 1

    proto1 = encode_protobuf(major)
    proto2 = encode_protobuf(login_data)

    return encrypt_aes(proto1), encrypt_aes(proto2)


async def major_login(payload, login_url, release_version):
    try:
        url = f"{login_url}MajorLogin"
        headers = {
            "Accept": "*/*",
            "Authorization": "Bearer ",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[MAJOR LOGIN] Status: {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content[64:], raw_fields={22, 23})

                if 1 in decoded and 8 in decoded:
                    return decoded

                print(f"{Fore.CYAN}[MAJOR LOGIN]{Style.RESET_ALL} response: {Fore.GREEN}{json.dumps(decoded, indent=2, default=str)}{Style.RESET_ALL}")
                return None

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[MAJOR LOGIN] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[MAJOR LOGIN] Exception: {e}{Style.RESET_ALL}")
        return None


async def change_bio(bio_text, account_id, jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/UpdateSocialBasicInfo"
        fields = {
            5: "",
            6: "",
            8: str(bio_text),
            9: 1,
            11: "",
            12: "",
            16: ""
        }
        proto_bytes = encode_protobuf(fields)
        payload = encrypt_aes(proto_bytes)

        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[CHANGE BIO] HTTP {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content)
                print(f"{Fore.GREEN}[CHANGE BIO] Success — bio set to: {Fore.YELLOW}{bio_text}{Style.RESET_ALL}")
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[CHANGE BIO] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[CHANGE BIO] Exception: {e}{Style.RESET_ALL}")
        return None


async def choose_emote(emote_id, account_id, jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/ChooseEmote"
        fields = {
            "6": {
                "1": 1,
                "2": int(emote_id)
            }
        }
        proto_bytes = encode_protobuf(fields)
        payload = encrypt_aes(proto_bytes)

        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[CHOOSE EMOTE] HTTP {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content)
                print(f"{Fore.GREEN}[CHOOSE EMOTE] Success — emote={emote_id}{Style.RESET_ALL}")
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[CHOOSE EMOTE] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[CHOOSE EMOTE] Exception: {e}{Style.RESET_ALL}")
        return None


async def accept_friend_request(target_uid, account_id, jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/ConfirmFriendRequest"
        fields = {
            "1": int(target_uid),
            "2": int(account_id)
        }
        proto_bytes = encode_protobuf(fields)
        payload = encrypt_aes(proto_bytes)
        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                if response.status == 200:
                    resp = await response.read()
                    print(f"{Fore.GREEN}[FRIEND ACCEPT] uid={target_uid} OK{Style.RESET_ALL}")
                    decoded = decode_protobuf(resp)
                    return decoded
                print(f"{Fore.RED}[FRIEND ACCEPT] HTTP {response.status}{Style.RESET_ALL}")
                return None
    except Exception as e:
        print(f"{Fore.RED}[FRIEND ACCEPT ERROR] {e}{Style.RESET_ALL}")
        return None


async def get_login_data(payload, jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/GetLoginData"
        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[LOGIN DATA] Status: {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content, raw_fields={44})
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[LOGIN DATA] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[LOGIN DATA] Exception: {e}{Style.RESET_ALL}")
        return None


async def give_account_newbie_roles(jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/GiveAccountNewbieRoles"
        fields = {
            1: 3
        }
        proto_bytes = encode_protobuf(fields)
        payload = encrypt_aes(proto_bytes)

        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[NEWBIE ROLES] HTTP {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content)
                print(f"{Fore.GREEN}[NEWBIE ROLES] Success{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[NEWBIE ROLES] response: {json.dumps(decoded, indent=2, default=str)}{Style.RESET_ALL}")
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[NEWBIE ROLES] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[NEWBIE ROLES] Exception: {e}{Style.RESET_ALL}")
        return None


async def claim_avatar_proficiency_award(jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/ClaimAvatarProficiencyAward"
        fields = {
            1: 101000011,
            2: 1
        }
        proto_bytes = encode_protobuf(fields)
        payload = encrypt_aes(proto_bytes)

        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[CLAIM AVATAR PROF] HTTP {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content)
                print(f"{Fore.GREEN}[CLAIM AVATAR PROF] Success{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[CLAIM AVATAR PROF] response: {json.dumps(decoded, indent=2, default=str)}{Style.RESET_ALL}")
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[CLAIM AVATAR PROF] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[CLAIM AVATAR PROF] Exception: {e}{Style.RESET_ALL}")
        return None


async def choose_head_pic(jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/ChooseHeadPic"
        fields = {
            1: 902000119
        }
        proto_bytes = encode_protobuf(fields)
        payload = encrypt_aes(proto_bytes)

        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[CHOOSE HEAD PIC] HTTP {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content)
                print(f"{Fore.GREEN}[CHOOSE HEAD PIC] Success{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[CHOOSE HEAD PIC] response: {json.dumps(decoded, indent=2, default=str)}{Style.RESET_ALL}")
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[CHOOSE HEAD PIC] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[CHOOSE HEAD PIC] Exception: {e}{Style.RESET_ALL}")
        return None


async def select_preset_loadout(jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/SelectPresetLoadout"
        fields = {
            "1": {
                "1": 101000037
            },
            "2": {
                "1": 101000037,
                "2": {
                    "0": ""
                },
                "3": {
                    "88": "c6258a20"
                },
                "4": {
                    "0": 0
                }
            },
            "6": {
                "1": {
                    "1": 1,
                    "2": 101000037,
                    "3": {
                        "1": 3,
                        "2": 4106
                    },
                    "6": "PRESET 1"
                }
            },
            "11": 1
        }
        proto_bytes = encode_protobuf(fields)
        payload = encrypt_aes(proto_bytes)

        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[SELECT PRESET] HTTP {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content)
                print(f"{Fore.GREEN}[SELECT PRESET] Success{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[SELECT PRESET] response: {json.dumps(decoded, indent=2, default=str)}{Style.RESET_ALL}")
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[SELECT PRESET] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[SELECT PRESET] Exception: {e}{Style.RESET_ALL}")
        return None


async def request_join_clan(clan_id, jwt_token, server_url, release_version):
    try:
        url = f"{server_url}/RequestJoinClan"
        fields = {"1": int(clan_id), "2": 1}
        proto_bytes = encode_protobuf(fields)
        payload = encrypt_aes(proto_bytes)

        headers = {
            "Accept": "*/*",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": "2018.4.12f1"
        }

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, data=payload, ssl=ssl_context) as response:
                content = await response.read()

                if response.status != 200:
                    print(f"{Fore.RED}[REQUEST JOIN CLAN] HTTP {response.status}{Style.RESET_ALL}")
                    return None

                decoded = decode_protobuf(content)
                print(f"{Fore.GREEN}[REQUEST JOIN CLAN] Success clan_id={clan_id}{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[REQUEST JOIN CLAN] response: {json.dumps(decoded, indent=2, default=str)}{Style.RESET_ALL}")
                return decoded

    except asyncio.TimeoutError:
        print(f"{Fore.RED}[REQUEST JOIN CLAN] TimeoutError{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[REQUEST JOIN CLAN] Exception: {e}{Style.RESET_ALL}")
        return None


async def _auto_play(account_id, region, game_version, key, iv, writers, shared):
    leader_uid = shared["leader_uid"]
    total      = len(shared["all_account_ids"])
    cycle      = 0
    await asyncio.sleep(1)

    while True:
        cycle += 1
        tag = f"{Fore.CYAN}[AUTO:{account_id}#{cycle}]{Style.RESET_ALL}"

        # সব account login হয়ে real id আসা পর্যন্ত wait (max 60s)
        for _ in range(120):
            idm = shared["account_id_map"]
            if len(idm) >= total and all(r in shared["cycle_done"] for r in idm.values()):
                break
            await asyncio.sleep(0.5)

        real_ids = list(shared["account_id_map"].values())
        events   = [shared["cycle_done"][r] for r in real_ids if r in shared["cycle_done"]]

        # সবাই online না হওয়া পর্যন্ত wait
        if not await _wait_all(events, 60):
            print(f"{tag} {Fore.YELLOW}Not all online in 60s, retrying...{Style.RESET_ALL}")
            await asyncio.sleep(3)
            continue

        for e in events:
            e.clear()                     # এই cycle এর "match done" tracking
        shared["all_joined"].clear()

        # ---- team create ----
        print(f"{tag} Creating BR Rank team...")
        await send_packet(create_team_br_rank(region, game_version, key, iv), 'online',
                          chat_writer=writers.get('chat'), online_writer=writers.get('online'))
        await asyncio.sleep(2)

        # ---- invite ----
        others_guest = [u for u in shared["all_account_ids"] if u != leader_uid]
        for guest_uid in others_guest:
            real_id = shared["account_id_map"].get(guest_uid)
            if not real_id:
                print(f"{tag} {Fore.RED}No real id for {guest_uid}, skip{Style.RESET_ALL}")
                continue
            await send_packet(invite_player_in_team(real_id, key, iv), 'online',
                              chat_writer=writers.get('chat'), online_writer=writers.get('online'))
            await asyncio.sleep(0.3)

        # ---- সবাই join না হলে 30s পর এমনিই start ----
        try:
            await asyncio.wait_for(shared["all_joined"].wait(), timeout=30)
            print(f"{tag} {Fore.GREEN}All joined, starting{Style.RESET_ALL}")
        except asyncio.TimeoutError:
            print(f"{tag} {Fore.YELLOW}30s timeout, starting anyway{Style.RESET_ALL}")

        await send_packet(start_game(account_id, key, iv), 'online',
                          chat_writer=writers.get('chat'), online_writer=writers.get('online'))

        # ---- সব account এর 0300 -> close -> join -> reconnect শেষ হওয়া পর্যন্ত wait ----
        if await _wait_all(events, 60):
            print(f"{tag} {Fore.GREEN}All accounts entered match & reconnected -> next cycle{Style.RESET_ALL}")
        else:
            print(f"{tag} {Fore.RED}Match wait timeout, resetting team{Style.RESET_ALL}")
            await send_packet(exit_game(key, iv), 'online',
                              chat_writer=writers.get('chat'), online_writer=writers.get('online'))
            await send_packet(exit_team(account_id, key, iv), 'online',
                              chat_writer=writers.get('chat'), online_writer=writers.get('online'))
            await asyncio.sleep(2)
            for e in events:
                e.set()                   # stuck account থাকলেও loop চলবে

        await asyncio.sleep(1)


async def run_account(guest_uid, guest_password,
                      game_version, release_version, login_url,
                      gop_url_1, vercfg_sign, field_106,
                      shared):

    print(f"{Fore.CYAN}[ACCOUNT:{guest_uid}] Starting...{Style.RESET_ALL}")

    access_token, open_id, platform = await token_grant(
        guest_uid, guest_password, gop_url_1, game_version)
    if not access_token:
        print(f"{Fore.RED}[ACCOUNT:{guest_uid}] Token grant failed!{Style.RESET_ALL}")
        return

    major_login_payload, login_data_payload = await get_payload(
        access_token, open_id, platform, game_version, field_106, vercfg_sign)

    major_login_response = await major_login(major_login_payload, login_url, release_version)
    if not major_login_response:
        print(f"{Fore.RED}[ACCOUNT:{guest_uid}] MajorLogin failed!{Style.RESET_ALL}")
        return

    account_id     = major_login_response.get(1)
    shared["account_id_map"][guest_uid] = account_id
    shared["account_id_map"][guest_uid] = account_id
    shared["cycle_done"].setdefault(account_id, asyncio.Event())
    region         = major_login_response.get(2)
    jwt_token      = major_login_response.get(8)
    server_url     = major_login_response.get(10)
    stronghold_raw = major_login_response.get(16, "")
    timestamp      = major_login_response.get(21)
    key            = major_login_response.get(22)
    iv             = major_login_response.get(23)

    print(f"{Fore.GREEN}[ACCOUNT:{guest_uid}] account_id={account_id} region={region}{Style.RESET_ALL}")

    await change_bio(bio_text, account_id, jwt_token, server_url, release_version)
    await choose_emote(default_emote_id, account_id, jwt_token, server_url, release_version)
    await give_account_newbie_roles(jwt_token, server_url, release_version)
    await claim_avatar_proficiency_award(jwt_token, server_url, release_version)
    await choose_head_pic(jwt_token, server_url, release_version)
    await select_preset_loadout(jwt_token, server_url, release_version)
    await request_join_clan(target_clan_id, jwt_token, server_url, release_version)

    login_data_response = await get_login_data(login_data_payload, jwt_token, server_url, release_version)
    if not login_data_response:
        print(f"{Fore.RED}[ACCOUNT:{guest_uid}] GetLoginData failed!{Style.RESET_ALL}")
        return

    chat_server   = login_data_response.get(32)
    online_server = login_data_response.get(14)
    nickname      = login_data_response.get(4)

    print(f"{Fore.GREEN}[ACCOUNT:{guest_uid}] nickname={nickname} chat={chat_server} online={online_server}{Style.RESET_ALL}")

    chat_ip,   chat_port   = chat_server.split(":")
    online_ip, online_port = online_server.split(":")

    auth_chat   = bytes.fromhex(build_auth_packet(account_id, jwt_token, timestamp, key, iv, 'chat'))
    auth_online = bytes.fromhex(build_auth_packet(account_id, jwt_token, timestamp, key, iv, 'online'))

    writers     = {'chat': None, 'online': None}
    ready_event = asyncio.Event()

    is_leader = (guest_uid == shared["leader_uid"])

    chat_task = asyncio.create_task(tcp_chat(
        chat_ip, chat_port, auth_chat, key, iv, ready_event,
        account_id, region, game_version, release_version,
        server_url, jwt_token, writers
    ))
    await ready_event.wait()
    online_task = asyncio.create_task(tcp_online(
        online_ip, online_port, auth_online, key, iv,
        account_id, region, game_version, release_version,
        server_url, jwt_token, stronghold_raw, writers, shared
    ))

    if is_leader:
        asyncio.create_task(_auto_play(
            account_id, region, game_version, key, iv, writers, shared
        ))

    print(f"{Fore.GREEN}[ACCOUNT:{guest_uid}] LIVE!{Style.RESET_ALL}")
    await asyncio.gather(chat_task, online_task)


async def main():
    game_version, release_version, login_url, gop_url_1, gop_url_2, vercfg_sign, field_106 = await update()

    if not gop_url_1 or not login_url or not game_version:
        print(f"{Fore.RED}[MAIN] update() failed{Style.RESET_ALL}")
        return

    if not login_url.endswith("/"):
        login_url += "/"

    print(ui_box("VERSION", [
        ("Game",    game_version,    Fore.GREEN),
        ("Release", release_version, Fore.YELLOW),
    ], Fore.CYAN), flush=True)

    if os.environ.get("FF_BOT_GENERATED") != "1":
        await generate_accounts(game_version, release_version, login_url, gop_url_1,
                                os.environ.get("FF_BOT_REGION", "BD"))
        os.environ["FF_BOT_GENERATED"] = "1"

    accounts = load_accounts("accounts.json")
    if not accounts:
        print(f"{Fore.RED}[MAIN] No accounts found!{Style.RESET_ALL}")
        return

    shared = {
        "all_account_ids": [uid for uid, _ in accounts],
        "leader_uid":      accounts[0][0],
        "online_events":   {},
        "all_joined":      asyncio.Event(),
        "account_id_map":  {},
        "cycle_done":      {},      # <-- নতুন
    }

    tasks = [
        asyncio.create_task(run_account(
            uid, pwd,
            game_version, release_version, login_url,
            gop_url_1, vercfg_sign, field_106,
            shared
        ))
        for uid, pwd in accounts
    ]

    print(f"{Fore.GREEN}[MAIN] Running {len(tasks)} account(s) simultaneously{Style.RESET_ALL}")
    await asyncio.gather(*tasks)


async def run():
    try:
        print(f"{Fore.CYAN}[RUNNER] Starting...{Style.RESET_ALL}")
        await asyncio.wait_for(main(), timeout=6 * 60 * 60)
    except asyncio.TimeoutError:
        print(f"{Fore.YELLOW}[RUNNER] 6h reached — restarting...{Style.RESET_ALL}")
    except asyncio.CancelledError:
        raise
    except Exception as e:
        print(f"{Fore.RED}[RUNNER] Error: {e}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[RUNNER] Restarting in 3s...{Style.RESET_ALL}")
        await asyncio.sleep(3)



# Web mode: CLI entry disabled. Launch via app.py / Railway.
def _cli_disabled():
    raise RuntimeError("CLI entry disabled — use web dashboard")

if __name__ == "__main__" and os.environ.get("FF_BOT_ALLOW_CLI") == "1":
    pass
