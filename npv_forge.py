import os, re, ssl, json, time, socket, subprocess
from datetime import datetime
from urllib.parse import urlparse, parse_qs, urlencode, quote, unquote

G, Y, R, C, M, W, B, D, E = "\033[92m", "\033[93m", "\033[91m", "\033[96m", "\033[95m", "\033[97m", "\033[1m", "\033[2m", "\033[0m"
OUT = os.path.expanduser("~/storage/downloads/NPV_Configs")
OUT = OUT if os.path.exists(os.path.expanduser("~/storage/downloads")) else os.getcwd()
os.makedirs(OUT, exist_ok=True)
MANUAL_SLOT = None

def get_slots():
    def rp(p):
        try: return subprocess.check_output(["getprop", p], timeout=1.5, stderr=subprocess.DEVNULL).decode().strip()
        except Exception: return ""
    s0 = rp("gsm.operator.alpha0") or rp("gsm.sim.operator.alpha0")
    s1 = rp("gsm.operator.alpha1") or rp("gsm.sim.operator.alpha1")
    raw = rp("gsm.operator.alpha") or rp("gsm.sim.operator.alpha")
    parts = [p.strip() for p in raw.split(",")] if raw else []
    return [s0 or (parts[0] if len(parts) > 0 else ""), s1 or (parts[1] if len(parts) > 1 else "")]

def get_network_name():
    def rp(p):
        try: return subprocess.check_output(["getprop", p], timeout=1.5, stderr=subprocess.DEVNULL).decode().strip()
        except Exception: return ""
    slots = get_slots()
    valid = [(i, n.upper()) for i, n in enumerate(slots) if n and n.lower() not in ("unknown", "no service", "emergency calls only")]
    if not valid: return "MOBILE_DATA"
    if len(valid) == 1: return valid[0][1]
    if MANUAL_SLOT in (0, 1) and slots[MANUAL_SLOT].strip(): return slots[MANUAL_SLOT].strip().upper()
    slot = None
    for prop in ("persist.radio.dualltecap", "persist.radio.defdualltecap", "persist.radio.ddssim", "ril.data.sim", "persist.sys.data.slot"):
        v = rp(prop)
        if v in ("0", "1"): slot = int(v); break
    if slot in (0, 1) and slots[slot].strip(): return slots[slot].strip().upper()
    return valid[0][1]

def banner():
    os.system("clear")
    print(f"{M}{B}  ╔════════════════════════════════════════════════════════╗")
    print(f"  ║          {M}███╗   ██╗██████╗ ██╗   ██╗{M}                   ║")
    print(f"  ║          {M}████╗  ██║██╔══██╗██║   ██║{M}                   ║")
    print(f"  ║          {M}██╔██╗ ██║██████╔╝██║   ██║{M}                   ║")
    print(f"  ║          {M}██║╚██╗██║██╔═══╝ ╚██╗ ██╔╝{M}                   ║")
    print(f"  ║          {M}██║ ╚████║██║      ╚████╔╝ {M}                   ║")
    print(f"  ║     {C}███████╗ ██████╗ ██████╗  ██████╗ ███████╗{M}         ║")
    print(f"  ║     {C}██╔════╝██╔═══██╗██╔══██╗██╔════╝ ██╔════╝{M}         ║")
    print(f"  ║     {C}█████╗  ██║   ██║██████╔╝██║  ███╗█████╗  {M}         ║")
    print(f"  ║     {C}██╔══╝  ██║   ██║██╔══██╗██║   ██║██╔══╝  {M}         ║")
    print(f"  ║     {C}██║     ╚██████╔╝██║  ██║╚██████╔╝███████╗{M}         ║")
    print(f"  ╠════════════════════════════════════════════════════════╣")
    print(f"  ║   {Y}⚡{E} {W}{B}Tech X Tolls by MK zee ZwAnE{E} {Y}⚡{E}   {C}[VLESS v5.0]{M}{B}   ║")
    print(f"  ╚════════════════════════════════════════════════════════╝{E}")
    print(f"  {W}Active SIM :{E} {G}{B}[*] {get_network_name()}{E}\n  {W}Output Dir :{E} {C}Downloads/NPV_Configs/{E}\n  {D}{C}──────────────────────────────────────────────────────────{E}\n")

def clean_dom(raw):
    head, _, _ = raw.partition("#")
    t = head.replace("\ufeff", "").strip().lower()
    return (urlparse(t if "://" in t else "http://" + t).hostname or "").strip(".") if t else ""

def parse_vless(uri):
    if not uri.strip().startswith("vless://"): return None
    p = urlparse(uri.strip()); qs = {k: next(iter(v)) for k, v in parse_qs(p.query).items()}
    return {"uuid": p.username or "", "addr": p.hostname or "", "srv": qs.get("host", "").strip() or p.hostname or "", "port": p.port or 443, "qs": qs}

def build_vless(base, bug, mode):
    qs = dict(base["qs"]); srv = base["srv"]
    addr = bug if mode == "1" else srv
    qs["host"] = srv; qs["sni"] = bug; qs["allowInsecure"] = "1"
    tag = "CF" if mode == "1" else "SNI"
    return f"vless://{base['uuid']}@{addr}:{base['port']}?{urlencode(qs, safe='/:')}#{quote(f'Mkzee-{tag}-{bug}')}"

def test_vless_live(b):
    qs = b["qs"]; cfg = os.path.join(OUT, ".tmp_x.json")
    open(cfg, "w").write(json.dumps({"log": {"loglevel": "none"}, "inbounds": [{"port": 10899, "listen": "127.0.0.1", "protocol": "socks"}], "outbounds": [{"protocol": "vless", "settings": {"vnext": [{"address": b["addr"], "port": b["port"], "users": [{"id": b["uuid"], "encryption": "none"}]}]}, "streamSettings": {"network": qs.get("type", "ws"), "security": qs.get("security", "tls"), "wsSettings": {"path": unquote(qs.get("path", "/")), "headers": {"Host": qs.get("host", b["addr"])}}, "tlsSettings": {"allowInsecure": True, "serverName": qs.get("sni", b["addr"])}}}]}))
    pr = subprocess.Popen(["xray", "run", "-c", cfg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.2)
    t0 = time.time()
    try:
        code = subprocess.check_output(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "--socks5-hostname", "127.0.0.1:10899", "--max-time", "8", "http://gstatic.com"], timeout=10).decode().strip()
        ms = round((time.time() - t0) * 1000)
        return (code in ("200", "204")), f"HTTP {code or '000'} | {ms}ms"
    except Exception as e:
        return False, str(e)[:30]
    finally:
        pr.terminate()
        if os.path.exists(cfg): os.remove(cfg)

while True:
    banner()
    print(f"  {C}[1]{E} {W}Smart Single VLESS Builder {D}(Auto-CDN / Direct SNI){E}")
    print(f"  {C}[2]{E} {W}Batch VLESS Pack Builder {D}(From Ghost_Results .txt){E}")
    print(f"  {C}[3]{E} {W}Live Xray Tunnel Validator {D}(Tests real throughput){E}")
    print(f"  {C}[4]{E} {W}Switch Active SIM {D}(Instant flip SIM 1 <-> SIM 2){E}")
    print(f"  {C}[5]{E} {W}Back to MKZEE Master Hub{E}\n")
    ch = input(f"  {C}{B}npv@mkzee ~>{E} ").strip()

    if ch in ("1", "2"):
        base = parse_vless(input(f"  {W}Paste base vless:// link:{E} ").strip())
        if not base or not base["uuid"]: print(f"\n  {R}[!] Invalid vless:// URI.{E}"); input(f"  {C}Press Enter...{E}"); continue
        print(f"  {G}[+] Server:{E} {W}{base['srv']}:{base['port']}{E} {D}({base['qs'].get('type','ws')}/{base['qs'].get('security','tls')}){E}")
        m = input(f"  {C}Mode [1=Cloudflare CDN, 2=Direct SNI] (default 1):{E} ").strip() or "1"
        t0 = time.time()
        if ch == "1":
            bug = clean_dom(input(f"  {W}Zero-rated host:{E} "))
            if not bug: continue
            lnk = build_vless(base, bug, m)
            out_f = os.path.join(OUT, f"npv_{bug}_{datetime.now().strftime('%H-%M-%S')}.txt")
            open(out_f, "w").write(lnk)
            el = round(time.time() - t0, 2)
            print(f"\n  {G}{B}[+] Generated VLESS Link:{E}\n  {W}{lnk}{E}")
            print(f"\n  {G}{B}+===================================================+")
            print(f"  |         NPV FORGE REPORT ({get_network_name():<18})    |")
            print(f"  +===================================================+")
            print(f"  |  {G}Config Mode              : {W}{'Cloudflare CDN' if m=='1' else 'Direct SNI':<22}{G}|")
            print(f"  |  {C}Links Built              : {W}{'1':<22}{G}|")
            print(f"  |  {M}Total Build Time         : {W}{str(el)+'s':<22}{G}|")
            print(f"  +===================================================+{E}")
            print(f"  {W}Saved -> {C}Downloads/NPV_Configs/{os.path.basename(out_f)}{E}\n")
        else:
            p = input(f"  {W}Host .txt filename:{E} ").strip(); dl = os.path.expanduser("~/storage/downloads")
            f = p if os.path.exists(p) else next((os.path.join(r, fn) for r, _, fs in os.walk(dl) for fn in fs if fn.lower() == os.path.basename(p).lower()), None)
            if not f: print(f"\n  {R}[!] File not found.{E}"); input(f"  {C}Press Enter...{E}"); continue
            hosts = list(dict.fromkeys([clean_dom(l) for l in open(f, errors="ignore") if clean_dom(l)]))
            lnks = [build_vless(base, h, m) for h in hosts]
            out_b = os.path.join(OUT, f"npv_batch_{len(lnks)}hosts_{datetime.now().strftime('%H-%M-%S')}.txt")
            open(out_b, "w").write("\n".join(lnks))
            el = round(time.time() - t0, 2)
            print(f"\n  {G}{B}+===================================================+")
            print(f"  |         NPV BATCH REPORT ({get_network_name():<18})    |")
            print(f"  +===================================================+")
            print(f"  |  {G}Config Mode              : {W}{'Cloudflare CDN' if m=='1' else 'Direct SNI':<22}{G}|")
            print(f"  |  {C}Total Links Generated    : {W}{len(lnks):<22}{G}|")
            print(f"  |  {M}Total Build Time         : {W}{str(el)+'s':<22}{G}|")
            print(f"  +===================================================+{E}")
            print(f"  {W}Saved -> {C}Downloads/NPV_Configs/{os.path.basename(out_b)}{E}\n")
        input(f"  {C}Press Enter...{E}")
    elif ch == "3":
        b = parse_vless(input(f"  {W}Paste vless:// link to live-test:{E} ").strip())
        if b:
            print(f"  {Y}[*] Spinning up local Xray tunnel & testing HTTP 204...{E}")
            ok, msg = test_vless_live(b)
            print(f"\n  {G if ok else R}{B}+===================================================+")
            print(f"  |         LIVE XRAY TUNNEL DIAGNOSTIC             |")
            print(f"  +===================================================+")
            print(f"  |  {W}Tunnel Status            : {'CONNECTED [PASS]' if ok else 'FAILED [0 B]':<22}{G if ok else R}|")
            print(f"  |  {C}Probe Result             : {W}{msg:<22}{G if ok else R}|")
            print(f"  +===================================================+{E}\n")
        input(f"  {C}Press Enter...{E}")
    elif ch == "4": MANUAL_SLOT = 1 if get_network_name() == get_slots()[0].upper() else 0
    elif ch == "5": break
