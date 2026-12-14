import os, re, ssl, sys, time, socket, subprocess, http.client, urllib.request, urllib.parse
from datetime import datetime
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed

G, Y, R, C, M, W, B, D, E = "\033[92m", "\033[93m", "\033[91m", "\033[96m", "\033[95m", "\033[97m", "\033[1m", "\033[2m", "\033[0m"
OUT = os.path.expanduser("~/storage/downloads/Ultimate_Results")
OUT = OUT if os.path.exists(os.path.expanduser("~/storage/downloads")) else os.getcwd()
os.makedirs(OUT, exist_ok=True)
CAP = ["outofdata", "recharge", "topup", "captive", "portal", "no-data", "bundle", "airtime", "vodacom.co.za/vas", "mtn.co.za/data", "telkom.co.za", "cellc.co.za"]
LAST_FILES, MANUAL_SLOT = [], None
DOTS = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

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

def vpn_on():
    try: return any(x in open("/proc/net/route").read() for x in ("tun0", "ppp0", "wg0"))
    except Exception: return False

def banner():
    os.system("clear")
    st = f"{R}{B}VPN ACTIVE (TURN OFF FOR 0MB){E}" if vpn_on() else f"{G}{B}{get_network_name()} (DIRECT SIM){E}"
    print(f"{Y}{B}  ╔════════════════════════════════════════════════════════╗")
    print(f"  ║  {Y}╦ ╦╦ ╔╦╗╦╔╦╗╔═╗╔╦╗╔═╗{C}   {W}CAP & SPEED ENGINE{Y}             ║")
    print(f"  ║  {Y}║ ║║  ║ ║║║║╠═╣ ║ ║╣ {C}   {M}PRECISION v7.5{Y}                 ║")
    print(f"  ║  {Y}╚═╝╩═╝╩ ╩╩ ╩╩ ╩ ╩ ╚═╝{C}   {G}[UNLIMITED / LIMITED]{Y}          ║")
    print(f"  ╠════════════════════════════════════════════════════════╣")
    print(f"  ║   {C}⚡{E} {W}{B}Tech X Tolls by MK zee ZwAnE{E} {C}⚡{E}  {Y}[DOUBLE-LINE]{Y}{B}  ║")
    print(f"  ╚════════════════════════════════════════════════════════╝{E}")
    print(f"  {W}Network :{E} {st}\n  {W}Storage :{E} {C}Downloads/Ultimate_Results/{E}\n  {D}{C}──────────────────────────────────────────────────────────{E}\n")

def clean_dom(raw):
    head, _, _ = raw.partition("#")
    t = head.replace("\ufeff", "").strip().lower()
    return (urlparse(t if "://" in t else "http://" + t).hostname or "").strip(".") if t else ""

def probe_bw(h, tls, to):
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    try:
        t0 = time.time()
        with urllib.request.urlopen(urllib.request.Request(f"{'https' if tls else 'http'}://{h}/", headers={"User-Agent": "Mozilla/5.0"}), timeout=to, context=ctx if tls else None) as r:
            if "x-ratelimit" in str(r.headers).lower() or r.status == 429: return ("Rate-Limited", "[LIMITED]")
            sl, tb = [], 0
            while time.time() - t0 < 5.0:
                st = time.time(); ch = r.read(65536)
                if not ch: break
                tb += len(ch); sl.append((len(ch) * 8) / (max(0.01, time.time() - st) * 1000))
            avg = (tb * 8) / (max(0.05, time.time() - t0) * 1000)
            spd = f"{avg/1000:.1f} Mbps" if avg >= 1000 else f"{avg:.0f} kbps"
            if (len(sl) >= 3 and sl[-1] < 140 and max(sl) > 500) or (tb > 32768 and avg < 150): return (spd, "[LIMITED]")
            return (spd, "[UNLIMITED]")
    except Exception: return ("Blocked Stream", "[LIMITED]")

def check(raw_h, to):
    h = clean_dom(raw_h)
    if not h or "." not in h: return ("DEAD", h, "", "")
    t0, tls, tv = time.time(), False, "No-TLS"
    try:
        if socket.gethostbyname(h).startswith(("127.", "0.", "10.", "192.168.", "100.64.")): return ("BLOCKED", h, "Sinkhole", "[LIMITED]")
    except Exception: return ("DEAD", h, "", "")
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    try:
        with socket.create_connection((h, 443), timeout=to) as s:
            with ctx.wrap_socket(s, server_hostname=h) as ss: tls, tv = True, ss.version()
    except Exception: pass
    try:
        c = http.client.HTTPSConnection(h, timeout=to, context=ctx) if tls else http.client.HTTPConnection(h, timeout=to)
        c.request("GET", "/", headers={"Host": h, "User-Agent": "Mozilla/5.0", "Connection": "close"})
        r = c.getresponse(); st = r.status; srv = r.getheader("Server", "Origin"); cf = r.getheader("CF-RAY", ""); cdn = "Cloudflare" if cf or "cloudflare" in srv.lower() else ("CloudFront" if "cloudfront" in srv.lower() else srv); body = r.read(2048).decode(errors="ignore").lower(); ms = round((time.time() - t0) * 1000); c.close()
        if any(k in body for k in CAP): return ("BLOCKED", h, "Portal", "[LIMITED]")
        if st in (200, 201, 202, 204, 206):
            spd, tag = probe_bw(h, tls, to)
            return ("WORKING", h, f"HTTP {st} | {ms}ms | {tv} | {cdn} | {spd}", tag)
        if tls: return ("HIDDEN", h, f"HTTP {st} | {ms}ms | {tv} | {cdn}", "[LIMITED - SNI]")
    except Exception: pass
    return ("DEAD", h, "", "")

def run_stress(url, secs):
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    print(f"\n  {M}{B}⣿⣾⣽⣻⢿⡿⣟⣯ {C}60-SECOND CAP PROFILER ENGAGED {M}⣿⣾⣽⣻⢿⡿⣟⣯{E}")
    t0 = last = time.time(); tb = ib = tick = 0
    try:
        while time.time() - t0 < secs:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=10, context=ctx) as r:
                while time.time() - t0 < secs:
                    ch = r.read(65536)
                    if not ch: break
                    tb += len(ch); ib += len(ch); now = time.time()
                    if now - last >= 2.0:
                        tick += 1; sp = DOTS[tick % len(DOTS)]; k = (ib * 8) / ((now - last) * 1000)
                        print(f"  {C}{sp} [{int(now-t0):>2}s]{E} Pulled: {W}{tb/(1024*1024):>6.2f} MB{E} | Speed: {G if k>250 else R}{k:>7.1f} kbps{E}")
                        ib = 0; last = now
    except Exception as e: print(f"  {R}[!] Cut-off at {tb/(1024*1024):.2f} MB ({e}){E}")
    el = round(time.time() - t0, 2); avg = (tb * 8) / (max(0.1, el) * 1000)
    print(f"  {M}⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽{E}")
    print(f"\n  {G if avg>=160 else R}{B}╔═══════════════════════════════════════════════════╗\n  ║         CAP PROFILER REPORT ({get_network_name():<16})    ║\n  ╠═══════════════════════════════════════════════════╣")
    print(f"  ║  {W}Data Transferred         : {C}{str(round(tb/(1024*1024),2))+' MB':<22}{G if avg>=160 else R}║\n  ║  {W}Average Speed            : {Y}{str(round(avg,1))+' kbps':<22}{G if avg>=160 else R}║")
    print(f"  ║  {W}Classification           : {'[UNLIMITED]' if avg>=160 else '[LIMITED]':<22}{G if avg>=160 else R}║\n  ║  {M}Total Test Time          : {W}{str(el)+'s':<22}{G if avg>=160 else R}║\n  ╚═══════════════════════════════════════════════════╝{E}\n")

while True:
    banner()
    print(f"  {C}⟦1⟧{E} {W}Bulk Scan Host File {D}(Auto-labels [UNLIMITED] / [LIMITED]){E}\n  {C}⟦2⟧{E} {W}Manual Host Cap Scan {D}(Type 1 or more hosts){E}")
    print(f"  {C}⟦3⟧{E} {W}Exact Cap & Limit Profiler {D}(60s stream test){E}\n  {C}⟦4⟧{E} {W}Rescan Last Working & Hidden Hosts{E}")
    print(f"  {C}⟦5⟧{E} {W}Switch Active SIM {D}(Flip SIM 1 <-> SIM 2){E}\n  {C}⟦6⟧{E} {W}Back to MKZEE Master Hub{E}\n")
    ch = input(f"  {M}{B}⚡ ultimate@mkzee ~>{E} ").strip()
    if ch in ("1", "2", "4"):
        if ch == "1":
            p = input(f"  {W}Enter .txt filename: {E}").strip(); dl = os.path.expanduser("~/storage/downloads")
            f = p if os.path.exists(p) else next((os.path.join(r, fn) for r, _, fs in os.walk(dl) for fn in fs if fn.lower() == os.path.basename(p).lower()), None)
            if not f: print(f"\n  {R}[!] File not found.{E}"); input(); continue
            raw = open(f, errors="ignore").readlines(); lbl = os.path.basename(f).rpartition(".")[0]
        elif ch == "2": raw = re.split(r"[\s,]+", input(f"  {W}Type host(s): {E}").strip()); lbl = "manual"
        else:
            raw = [clean_dom(l) for fn in LAST_FILES if os.path.exists(fn) for l in open(fn) if clean_dom(l)]; lbl = "rescan"
            if not raw: print(f"\n  {R}[!] Run a scan first.{E}"); input(); continue
        tgs = list(dict.fromkeys([clean_dom(x) for x in raw if clean_dom(x)]))
        net_raw = get_network_name()
        print(f"\n  {M}{B}⣿⣾⣽⣻⢿⡿⣟⣯ {C}ULTIMATE CAP ENGINE ENGAGED {M}⣿⣾⣽⣻⢿⡿⣟⣯{E}")
        print(f"  {C}⡇{E} {W}Target Carrier :{E} {G}{B}{net_raw}{E}  |  {W}Hosts Queued :{E} {Y}{B}{len(tgs)}{E}")
        print(f"  {M}⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽{E}")
        t_start = time.time(); unl, lim, dead, dn = [], [], 0, 0
        with ThreadPoolExecutor(max_workers=40) as ex:
            for fut in as_completed({ex.submit(check, h, 4): h for h in tgs}):
                dn += 1; cat, h, inf, tag = fut.result(); sp = DOTS[dn % len(DOTS)]
                if "UNLIMITED" in tag: unl.append(h); print(f"  {G}{sp} [UNLIM]{E} {W}{h:<22}{E} {G}{inf}{E}")
                elif cat in ("WORKING", "HIDDEN"): lim.append(h); print(f"  {Y}{sp} [LIMIT]{E} {W}{h:<22}{E} {Y}{inf}{E}")
                else: dead += 1
        print(f"  {M}⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽{E}")
        net = re.sub(r"[^A-Za-z0-9_-]+", "_", net_raw).strip("_")
        out_u = os.path.join(OUT, f"{lbl}_{net}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}_unlimited.txt")
        open(out_u, "w").write("\n".join(unl)); LAST_FILES = [out_u]; el = round(time.time() - t_start, 2)
        t_str = f"{el}s ({round(len(tgs)/max(0.1, el), 1)} h/s)"
        print(f"\n  {G}{B}╔═══════════════════════════════════════════════════╗\n  ║      ULTIMATE CAP REPORT ({net_raw:<18})     ║\n  ╠═══════════════════════════════════════════════════╣")
        print(f"  ║  {G}[UNLIMITED] Hosts Found   : {W}{len(unl):<22}{G}║\n  ║  {Y}[LIMITED] / SNI Hosts     : {W}{len(lim):<22}{G}║")
        print(f"  ║  {D}{W}Dead / Blocked Hosts      : {W}{dead:<22}{G}║\n  ║  {M}Total Scan Time           : {W}{t_str:<22}{G}║\n  ╚═══════════════════════════════════════════════════╝{E}")
        print(f"  {W}Saved -> {C}Downloads/Ultimate_Results/{os.path.basename(out_u)}{E}\n"); input(f"  {C}Press Enter...{E}")
    elif ch == "3":
        u = input(f"  {W}Host or URL: {E}").strip()
        if u: run_stress(u if u.startswith("http") else f"https://{u}", 60)
        input(f"  {C}Press Enter...{E}")
    elif ch == "5": MANUAL_SLOT = 1 if get_network_name() == get_slots()[0].upper() else 0
    elif ch == "6": break
