import os, re, ssl, json, time, socket, subprocess, urllib.request
from datetime import datetime
from urllib.parse import urlparse

G, Y, R, C, M, W, B, D, E = "\033[92m", "\033[93m", "\033[91m", "\033[96m", "\033[95m", "\033[97m", "\033[1m", "\033[2m", "\033[0m"
OUT = os.path.expanduser("~/storage/downloads/NetPulse_Reports")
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
    print(f"{C}{B}  ╔════════════════════════════════════════════════════════╗")
    print(f"  ║          {C}███╗   ██╗███████╗████████╗{C}                   ║")
    print(f"  ║          {C}████╗  ██║██╔════╝╚══██╔══╝{C}                   ║")
    print(f"  ║          {C}██╔██╗ ██║█████╗     ██║   {C}                   ║")
    print(f"  ║          {C}██║╚██╗██║██╔══╝     ██║   {C}                   ║")
    print(f"  ║          {C}██║ ╚████║███████╗   ██║   {C}                   ║")
    print(f"  ║     {M}██████╗ ██╗   ██╗██╗     ███████╗███████╗{C}          ║")
    print(f"  ║     {M}██╔══██╗██║   ██║██║     ██╔════╝██╔════╝{C}          ║")
    print(f"  ║     {M}██████╔╝██║   ██║██║     ███████╗█████╗  {C}          ║")
    print(f"  ║     {M}██╔═══╝ ██║   ██║██║     ╚════██║██╔══╝  {C}          ║")
    print(f"  ║     {M}██║     ╚██████╔╝███████╗███████║███████╗{C}          ║")
    print(f"  ╠════════════════════════════════════════════════════════╣")
    print(f"  ║   {Y}⚡{E} {W}{B}Tech X Tolls by MK zee ZwAnE{E} {Y}⚡{E} {G}[DNS/SSL v3.0]{C}{B}  ║")
    print(f"  ╚════════════════════════════════════════════════════════╝{E}")
    print(f"  {W}Active SIM :{E} {G}{B}[*] {get_network_name()}{E}\n  {W}Output Dir :{E} {C}Downloads/NetPulse_Reports/{E}\n  {D}{C}──────────────────────────────────────────────────────────{E}\n")

def clean_dom(raw):
    head, _, _ = raw.partition("#")
    t = head.replace("\ufeff", "").strip().lower()
    return (urlparse(t if "://" in t else "http://" + t).hostname or "").strip(".") if t else ""

while True:
    banner()
    print(f"  {C}[1]{E} {W}IP, ASN & Hosting Infrastructure Lookup{E}")
    print(f"  {C}[2]{E} {W}SSL Certificate & Co-Hosted SAN Harvester{E}")
    print(f"  {C}[3]{E} {W}Carrier DNS Hijack & Sinkhole Audit{E}")
    print(f"  {C}[4]{E} {W}Switch Active SIM {D}(Instant flip SIM 1 <-> SIM 2){E}")
    print(f"  {C}[5]{E} {W}Back to MKZEE Master Hub{E}\n")
    ch = input(f"  {C}{B}netpulse@mkzee ~>{E} ").strip()

    if ch == "1":
        dom = clean_dom(input(f"  {W}Enter domain or IP:{E} "))
        if dom:
            t0 = time.time()
            try:
                ip = socket.gethostbyname(dom)
                info = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://ipinfo.io{ip}/json", headers={"User-Agent": "Mozilla/5.0"}), timeout=6).read().decode())
                el = round(time.time() - t0, 2)
                org = str(info.get("org", "Unknown"))[:22]
                loc = f"{info.get('city','')}, {info.get('country','')}"[:22]
                print(f"\n  {G}{B}+===================================================+")
                print(f"  |         IP & ASN INFRASTRUCTURE REPORT            |")
                print(f"  +===================================================+")
                print(f"  |  {G}Resolved IP              : {W}{ip:<22}{G}|")
                print(f"  |  {C}ASN / Hosting Owner      : {W}{org:<22}{G}|")
                print(f"  |  {Y}Server Location          : {W}{loc:<22}{G}|")
                print(f"  |  {M}Total Lookup Time        : {W}{str(el)+'s':<22}{G}|")
                print(f"  +===================================================+{E}\n")
            except Exception as e: print(f"  {R}[!] Failed: {e}{E}\n")
        input(f"  {C}Press Enter...{E}")
    elif ch == "2":
        dom = clean_dom(input(f"  {W}Enter domain:{E} "))
        if dom:
            t0 = time.time()
            try:
                ctx = ssl.create_default_context()
                with socket.create_connection((dom, 443), timeout=6) as s:
                    with ctx.wrap_socket(s, server_hostname=dom) as ss:
                        cert = ss.getpeercert()
                        sans = sorted(set(v.lstrip("*.") for t, v in cert.get("subjectAltName", ()) if t == "DNS" and "." in v))
                        el = round(time.time() - t0, 2)
                        for x in sans[:20]: print(f"   {C}->{E} {W}{x}{E}")
                        out_f = os.path.join(OUT, f"san_{dom}_{datetime.now().strftime('%H-%M-%S')}.txt")
                        open(out_f, "w").write("\n".join(sans))
                        print(f"\n  {G}{B}+===================================================+")
                        print(f"  |         SSL CERTIFICATE & SAN REPORT              |")
                        print(f"  +===================================================+")
                        print(f"  |  {G}TLS Protocol             : {W}{ss.version():<22}{G}|")
                        print(f"  |  {C}Co-Hosted SAN Domains    : {W}{len(sans):<22}{G}|")
                        print(f"  |  {M}Total Scan Time          : {W}{str(el)+'s':<22}{G}|")
                        print(f"  +===================================================+{E}")
                        print(f"  {W}Saved -> {C}Downloads/NetPulse_Reports/{os.path.basename(out_f)}{E}\n")
            except Exception as e: print(f"  {R}[!] Failed: {e}{E}\n")
        input(f"  {C}Press Enter...{E}")
    elif ch == "3":
        t0 = time.time(); clean_c = 0
        for d, exp in (("google.com", "OK"), ("cloudflare.com", "OK"), ("nonexistent-mkzee-99182.com", "NX")):
            try:
                ip = socket.gethostbyname(d)
                ok = (exp != "NX")
                if ok: clean_c += 1
                print(f"  {G if ok else R}[{'CLEAN ' if ok else 'HIJACK'}]{E} {W}{d:<28}{E} -> {ip}")
            except Exception:
                ok = (exp == "NX")
                if ok: clean_c += 1
                print(f"  {G if ok else R}[{'CLEAN ' if ok else 'FAILED'}]{E} {W}{d:<28}{E} -> NXDOMAIN")
        el = round(time.time() - t0, 2)
        print(f"\n  {G}{B}+===================================================+")
        print(f"  |         DNS INTEGRITY AUDIT REPORT                |")
        print(f"  +===================================================+")
        print(f"  |  {G}Passed Checks            : {W}{str(clean_c)+'/3':<22}{G}|")
        print(f"  |  {M}Total Audit Time         : {W}{str(el)+'s':<22}{G}|")
        print(f"  +===================================================+{E}\n")
        input(f"  {C}Press Enter...{E}")
    elif ch == "4": MANUAL_SLOT = 1 if get_network_name() == get_slots()[0].upper() else 0
    elif ch == "5": break
