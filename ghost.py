import os, re, ssl, sys, json, time, socket, subprocess, http.client, urllib.request
from datetime import datetime
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed

G, Y, R, C, M, W, B, D, E = "\033[92m", "\033[93m", "\033[91m", "\033[96m", "\033[95m", "\033[97m", "\033[1m", "\033[2m", "\033[0m"
OUT = os.path.expanduser("~/storage/downloads/Ghost_Results")
OUT = OUT if os.path.exists(os.path.expanduser("~/storage/downloads")) else os.getcwd()
os.makedirs(OUT, exist_ok=True)
CAP = ["outofdata", "out-of-data", "recharge", "topup", "top-up", "captive", "portal", "no-data", "nodata", "bundle", "airtime", "insufficient balance", "zero balance", "data depleted", "vodacom.co.za/vas", "mtn.co.za/data", "telkom.co.za/data", "cellc.co.za/data", "myvodacom", "mymtn"]
LAST_FILES, MANUAL_SLOT, DNS_CACHE = [], None, {}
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
    print(f"{G}{B}  ╔════════════════════════════════════════════════════════╗")
    print(f"  ║  {G}░██████╗░██╗░░██╗░█████╗░░██████╗████████╗{C}            {G}║")
    print(f"  ║  {G}██╔════╝░██║░░██║██╔══██╗██╔════╝╚══██╔══╝{C}  {W}PRO v8.0{G}  ║")
    print(f"  ║  {G}██║░░███╗███████║██║░░██║╚█████╗░░░░██║░░░{C}  {M}SHADE FX{G}  ║")
    print(f"  ║  {G}██║░░░██║██╔══██║██║░░██║░╚═══██╗░░░██║░░░{C}            {G}║")
    print(f"  ║  {G}╚██████╔╝██║░░██║╚█████╔╝██████╔╝░░░██║░░░{C}            {G}║")
    print(f"  ╠════════════════════════════════════════════════════════╣")
    print(f"  ║   {Y}⚡{E} {W}{B}Tech X Tolls by MK zee ZwAnE{E} {Y}⚡{E}  {C}[DOTTED SHADE]{G}{B}  ║")
    print(f"  ╚════════════════════════════════════════════════════════╝{E}")
    print(f"  {W}Network :{E} {st}\n  {W}Storage :{E} {C}Downloads/Ghost_Results/{E}\n  {D}{C}──────────────────────────────────────────────────────────{E}\n")

def isp_sig():
    def probe(item):
        d, path = item
        try:
            c = http.client.HTTPConnection(d, timeout=1.5); c.request("GET", path, headers={"User-Agent": "Mozilla/5.0"})
            r = c.getresponse(); loc = r.getheader("Location", "").lower(); c.close()
            return loc[:30] if r.status in (301, 302, 307, 308) and loc else ""
        except Exception: return ""
    with ThreadPoolExecutor(max_workers=3) as ex:
        return list({x for x in ex.map(probe, (("://gstatic.com", "/generate_204"), ("neverssl.com", "/"), ("://firefox.com", "/success.txt"))) if x})

def clean_dom(raw):
    head, _, _ = raw.partition("#")
    t = head.replace("\ufeff", "").strip().lower()
    return (urlparse(t if "://" in t else "http://" + t).hostname or "").strip(".") if t else ""

def check(raw_h, to, sigs):
    h = clean_dom(raw_h)
    if not h or "." not in h: return ("DEAD", h, "")
    t0, tls, tv = time.time(), False, "No-TLS"
    try:
        ip = DNS_CACHE.get(h) or socket.gethostbyname(h); DNS_CACHE[h] = ip
        if ip.startswith(("127.", "0.", "10.", "192.168.", "100.64.")): return ("BLOCKED", h, f"DNS Sinkhole ({ip})")
    except Exception: return ("DEAD", h, "DNS Unresolved")
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    raw_resp = ""
    try:
        with socket.create_connection((h, 443), timeout=to) as s:
            with ctx.wrap_socket(s, server_hostname=h) as ss:
                tls, tv = True, ss.version(); ss.settimeout(1.8)
                ss.sendall(f"GET / HTTP/1.1\r\nHost: {h}\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n".encode())
                raw_resp = ss.recv(4096).decode("utf-8", errors="ignore")
    except Exception:
        if not tls:
            try:
                with socket.create_connection((h, 80), timeout=to) as s:
                    s.settimeout(1.8); s.sendall(f"GET / HTTP/1.1\r\nHost: {h}\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n".encode())
                    raw_resp = s.recv(4096).decode("utf-8", errors="ignore")
            except Exception: return ("DEAD", h, "Timeout / Closed")
    ms = round((time.time() - t0) * 1000)
    if not raw_resp: return ("HIDDEN", h, f"SNI-Only | {ms}ms | {tv}") if tls else ("DEAD", h, "Empty Response")
    hdr_part, _, body_part = raw_resp.partition("\r\n\r\n"); lines = hdr_part.splitlines()
    m_st = re.search(r"HTTP/\d(?:\.\d)?\s+(\d{3})", lines[0]) if lines else None
    st = int(m_st.group(1)) if m_st else 0
    hdrs = {k.lower(): v.strip() for ln in lines[1:] if ":" in ln for k, _, v in [ln.partition(":")]}
    srv = hdrs.get("server", "Origin"); loc = hdrs.get("location", "").lower(); body = body_part[:2048].lower()
    cdn = "Cloudflare" if "cf-ray" in hdrs or "cloudflare" in srv.lower() else ("CloudFront" if "cloudfront" in srv.lower() else srv)
    if any(k in body for k in CAP): return ("BLOCKED", h, "Fake 200 ISP Portal")
    if st in (301, 302, 307, 308):
        if any(k in loc for k in CAP) or any(s in loc for s in sigs): return ("BLOCKED", h, f"ISP Redirect ({st})")
        return ("HIDDEN", h, f"HTTP {st} | {ms}ms | {tv} | {cdn}") if tls else ("BLOCKED", h, f"HTTP {st} Redirect")
    if st in (200, 201, 202, 204, 206): return ("WORKING", h, f"HTTP {st} | {ms}ms | {tv} | {cdn}")
    if st in (400, 401, 403, 404, 405, 421, 502, 503) and tls: return ("HIDDEN", h, f"HTTP {st} (SNI) | {ms}ms | {tv} | {cdn}")
    return ("BLOCKED", h, f"HTTP {st} | {cdn}")

def scan_targets(raw_list, th, to, label):
    global LAST_FILES
    if vpn_on() and input(f"\n  {R}[!] VPN is ON! Continue anyway? (y/n): {E}").strip().lower() != "y": return
    tgs = list(dict.fromkeys([clean_dom(x) for x in raw_list if clean_dom(x) and "." in clean_dom(x)]))
    if not tgs: return print(f"\n  {R}[!] No valid domains found.{E}")
    net_raw = get_network_name(); net = re.sub(r"[^A-Za-z0-9_-]+", "_", net_raw).strip("_")
    px = f"{label}_{net}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}"
    fw, fh, fb, fc, fcl = [os.path.join(OUT, f"{px}_{s}.txt") for s in ("working", "hidden", "blocked", "cdn_only", "clean_domains")]
    print(f"\n  {M}{B}⣿⣾⣽⣻⢿⡿⣟⣯ {C}GHOST MATRIX SCANNER ENGAGED {M}⣿⣾⣽⣻⢿⡿⣟⣯{E}")
    print(f"  {C}⡇{E} {W}Target Carrier :{E} {G}{B}{net_raw}{E}")
    print(f"  {C}⡇{E} {W}Hosts Queued   :{E} {Y}{B}{len(tgs)} hosts{E} {D}(Threads: {th} | Timeout: {to}s){E}")
    sigs = isp_sig()
    print(f"  {C}⡇{E} {G}✔ Ready! Scanning {len(tgs)} hosts live...{E}")
    print(f"  {M}⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽{E}")
    t_start = time.time(); w, hd, bk, cdns, dead, dn = [], [], [], [], 0, 0
    with ThreadPoolExecutor(max_workers=th) as ex:
        for f in as_completed({ex.submit(check, h, to, sigs): h for h in tgs}):
            dn += 1; cat, h, inf = f.result(); sp = DOTS[dn % len(DOTS)]
            if cat in ("WORKING", "HIDDEN") and any(k in inf.lower() for k in ("cloudflare", "cloudfront", "akamai", "fastly")): cdns.append(f"{h}  # [{cat}] {inf}")
            if cat == "WORKING": w.append(f"{h}  # {inf}"); print(f"  {G}{sp} [WORK]{E} {W}{h:<23}{E} {G}{inf}{E}")
            elif cat == "HIDDEN": hd.append(f"{h}  # {inf}"); print(f"  {Y}{sp} [HIDN]{E} {W}{h:<23}{E} {Y}{inf}{E}")
            elif cat == "BLOCKED": bk.append(f"{h}  # {inf}"); print(f"  {R}{sp} [BLKD]{E} {W}{h:<23}{E} {R}{inf}{E}")
            else:
                dead += 1
                if len(tgs) <= 10: print(f"  {D}{sp} [DEAD] {h:<23} {inf}{E}")
            if dn % 20 == 0 or dn == len(tgs):
                pct = int((dn / len(tgs)) * 100); rate = dn / max(0.1, time.time() - t_start)
                bar = "⣿" * int(14 * dn // len(tgs)) + "⣀" * (14 - int(14 * dn // len(tgs)))
                print(f"  {M}{sp}{C}[{bar}] {pct:>3}% ({dn}/{len(tgs)}) {rate:.1f}h/s {G}W:{len(w)} {Y}H:{len(hd)} {R}B:{len(bk)}{E}")
    print(f"  {M}⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽⣻⢿⡿⣟⣯⣿⣾⣽{E}")
    open(fw, "w").write("\n".join(w)); open(fh, "w").write("\n".join(hd)); open(fb, "w").write("\n".join(bk))
    if cdns: open(fc, "w").write("\n".join(cdns))
    cl = [clean_dom(x) for x in (w + hd) if clean_dom(x)]
    if cl: open(fcl, "w").write("\n".join(dict.fromkeys(cl)))
    LAST_FILES = [fw, fh]; elapsed = round(time.time() - t_start, 2)
    t_str = f"{elapsed}s ({round(len(tgs)/max(0.1, elapsed), 1)} h/s)"
    print(f"\n  {G}{B}╔═══════════════════════════════════════════════════╗\n  ║       GHOST SCAN REPORT ({net_raw:<18})      ║\n  ╠═══════════════════════════════════════════════════╣")
    print(f"  ║  {G}Working Zero-Rated Hosts : {W}{len(w):<22}{G}║\n  ║  {Y}Hidden Bug / SNI Hosts   : {W}{len(hd):<22}{G}║")
    print(f"  ║  {C}CDN-Backed (CF/CFnt/Aka) : {W}{len(cdns):<22}{G}║\n  ║  {R}Blocked / ISP Redirects  : {W}{len(bk):<22}{G}║")
    print(f"  ║  {D}{W}Dead / Unreachable Hosts : {W}{dead:<22}{G}║\n  ║  {M}Total Scan Time          : {W}{t_str:<22}{G}║\n  ╚═══════════════════════════════════════════════════╝{E}")
    print(f"  {W}Saved in Downloads/Ghost_Results/:{E}\n   {G}->{E} {os.path.basename(fw)}\n   {Y}->{E} {os.path.basename(fh)}")
    if cdns: print(f"   {C}->{E} {os.path.basename(fc)}")
    if cl: print(f"   {M}->{E} {os.path.basename(fcl)}")
    print(f"   {R}->{E} {os.path.basename(fb)}\n")

while True:
    banner()
    print(f"  {C}⟦1⟧{E} {W}Scan Host File {D}(Auto-finds .txt in Downloads){E}\n  {C}⟦2⟧{E} {W}Manual Host Scan {D}(Type 1 or more websites){E}")
    print(f"  {C}⟦3⟧{E} {W}Subdomain Finder & Auto-Scanner{E}\n  {C}⟦4⟧{E} {W}Rescan Engine {D}(Re-verify Last Working & Hidden){E}")
    print(f"  {C}⟦5⟧{E} {W}Switch Active SIM {D}(Flip SIM 1 <-> SIM 2){E}\n  {C}⟦6⟧{E} {W}Back to MKZEE Master Hub{E}\n")
    ch = input(f"  {M}{B}⚡ ghost@mkzee ~>{E} ").strip()
    if ch == "1":
        p = input(f"  {W}Enter .txt filename: {E}").strip(); dl = os.path.expanduser("~/storage/downloads")
        found = p if os.path.exists(p) else next((os.path.join(r, fn) for r, _, fs in os.walk(dl) for fn in fs if fn.lower() == os.path.basename(p).lower()), None)
        if found: scan_targets(open(found, errors="ignore").readlines(), int(input(f"  {W}Threads [1-1000] (default 50): {E}") or "50"), int(input(f"  {W}Timeout sec [1-15] (default 4): {E}") or "4"), os.path.basename(found).rpartition(".")[0] or "scan")
        else: print(f"\n  {R}[!] File not found.{E}")
        input(f"  {C}Press Enter...{E}")
    elif ch == "2": scan_targets(re.split(r"[\s,]+", input(f"  {W}Type host(s): {E}").strip()), 15, 4, "manual"); input(f"  {C}Press Enter...{E}")
    elif ch == "3":
        dom = clean_dom(input(f"  {W}Root domain (e.g. siyavula.com): {E}").strip()); subs = set([dom, f"www.{dom}"])
        try:
            raw = urllib.request.urlopen(f"https://hackertarget.com{dom}", timeout=10).read().decode(errors="ignore")
            for l in raw.splitlines():
                if "," in l: subs.add(clean_dom(l.partition(",")[0]))
        except Exception: pass
        print(f"  {G}[+] Discovered {len(subs)} unique subdomains!{E}")
        if input(f"  {Y}Scan all now? (y/n): {E}").lower() == "y": scan_targets(list(subs), 40, 4, f"subs_{dom.replace('.','_')}")
        input(f"  {C}Press Enter...{E}")
    elif ch == "4":
        cb = [clean_dom(l) for fn in LAST_FILES if os.path.exists(fn) for l in open(fn) if clean_dom(l)]
        if cb: scan_targets(cb, 25, 4, "rescan")
        else: print(f"\n  {R}[!] Run a scan first.{E}")
        input(f"  {C}Press Enter...{E}")
    elif ch == "5": MANUAL_SLOT = 1 if get_network_name() == get_slots()[0].upper() else 0
    elif ch == "6": break
