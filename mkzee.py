import os, sys, time, subprocess
from datetime import datetime

G, Y, R, C, M, W, B, D, E = "\033[92m", "\033[93m", "\033[91m", "\033[96m", "\033[95m", "\033[97m", "\033[1m", "\033[2m", "\033[0m"

def get_bat():
    try:
        out = subprocess.check_output(["dumpsys", "battery"], timeout=1.5, stderr=subprocess.DEVNULL).decode()
        for ln in out.splitlines():
            if "level:" in ln: return ln.split(":")[1].strip() + "%"
    except Exception: pass
    return "OK"

def vpn_stat():
    try: return f"{R}{B}VPN ON{E}" if any(x in open("/proc/net/route").read() for x in ("tun0", "ppp0", "wg0")) else f"{G}{B}SHIELD READY{E}"
    except Exception: return f"{G}{B}READY{E}"

while True:
    os.system("clear")
    now = datetime.now().strftime("%H:%M")
    print(f"{C}{B}  ╔════════════════════════════════════════════════════════╗")
    print(f"  ║  {C}███╗   ███╗██╗  ██╗   {M}███████╗███████╗███████╗{C}        ║")
    print(f"  ║  {C}████╗ ████║██║ ██╔╝   {M}╚══███╔╝██╔════╝██╔════╝{C}        ║")
    print(f"  ║  {C}██╔████╔██║█████╔╝    {M}  ███╔╝ █████╗  █████╗  {C}        ║")
    print(f"  ║  {C}██║╚██╔╝██║██╔═██╗    {M} ███╔╝  ██╔══╝  ██╔══╝  {C}        ║")
    print(f"  ║  {C}██║ ╚═╝ ██║██║  ██╗   {M}███████╗███████╗███████╗{C}        ║")
    print(f"  ║  {C}╚═╝     ╚═╝╚═╝  ╚═╝   {M}╚══════╝╚══════╝╚══════╝{C}        ║")
    print(f"  ╠════════════════════════════════════════════════════════╣")
    print(f"  ║   {Y}⚡{E} {W}{B}TECH X TOLLS BY MK ZEE ZWANE{E} {Y}⚡{E}   {C}[SUITE v11.5]{C}{B}  ║")
    print(f"  ╚════════════════════════════════════════════════════════╝{E}")
    print(f"  {W}Time:{E} {C}{now}{E}   {D}│{E}   {W}Status:{E} {vpn_stat()}   {D}│{E}   {W}Battery:{E} {G}{get_bat()}{E}")
    print(f"  {D}{C}──────────────────────────────────────────────────────────{E}\n")
    print(f"  {C}⟦1⟧{E} {G}{B}GHOST PRO v7.5{E}      {D}» High-Accuracy Host Scanner{E}")
    print(f"  {C}⟦2⟧{E} {Y}{B}ULTIMATE PRO v7.5{E}   {D}» [UNLIMITED] / [LIMITED] Engine{E}")
    print(f"  {C}⟦3⟧{E} {M}{B}NPV FORGE PRO v4.5{E}  {D}» Smart VLESS Builder & Tester{E}")
    print(f"  {C}⟦4⟧{E} {C}{B}NET PULSE PRO v2.5{E}  {D}» DNS Hijack, ASN & SSL SANs{E}")
    print(f"  {C}⟦5⟧{E} {W}Backup All 5 Tools to Phone Downloads{E}")
    print(f"  {C}⟦6⟧{E} {R}Exit Suite{E}\n")
    print(f"  {D}{C}──────────────────────────────────────────────────────────{E}")
    print(f"            {W}{B}⢀⣠⣴⣿⣿⣿⣿⣦⣄⡀{E}              {Y}{B}⢀⣠⣴⣾⡿⠟⠁{E}  {C}✦{E}")
    print(f"          {W}{B}⢠⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⡄{E}    {M}✦{E}    {Y}{B}⣠⣾⣿⣿⠟⠁{E}")
    print(f"         {W}{B}⢰⣿⣿⣿{C}⣠⣤⡀{W}⣿⣿{C}⣠⣤⡀{W}⣿⣿⣿⡆{E}      {Y}{B}⢰⣿⣿⣿⡟{E}     {M}•{E}")
    print(f"         {W}{B}⢸⣿⣿⣿{C}⣿⣿⡇{W}⣿⣿{C}⣿⣿⡇{W}⣿⣿⣿⡇{E}      {Y}{B}⢸⣿⣿⣿⡇{E}")
    print(f"         {W}{B}⢸⣿⣿⣿{C}⠙⠛⠁{W}⣿⣿{C}⠙⠛⠁{W}⣿⣿⣿⡇{E} {C}•{E}    {Y}{B}⢸⣿⣿⣿⣧{E}")
    print(f"         {W}{B}⢸⣿⣿⣿⣿⣿{M}⢠⣤⡄{W}⣿⣿⣿⣿⣿⡇{E}      {Y}{B}⠘⢿⣿⣿⣿⣷⣄{E}")
    print(f"         {W}{B}⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇{E}        {Y}{B}⠙⠿⣿⣿⣿⣷⣤{E}")
    print(f"         {W}{B}⠸⣿⠟⠻⣿⡿⠛⢿⡿⠛⢿⡿⠻⣿⠇{E}   {M}{B}[ GHOST NIGHT EDITION ]{E}")
    print(f"  {D}{C}──────────────────────────────────────────────────────────{E}\n")
    ch = input(f"  {M}{B}⚡ mkzee@precision ~>{E} ").strip()

    if ch == "1": subprocess.run(["python", os.path.expanduser("~/ghost.py")])
    elif ch == "2": subprocess.run(["python", os.path.expanduser("~/ultimate.py")])
    elif ch == "3": subprocess.run(["python", os.path.expanduser("~/npv_forge.py")])
    elif ch == "4": subprocess.run(["python", os.path.expanduser("~/net_pulse.py")])
    elif ch == "5":
        os.system("cp ~/ghost.py ~/ultimate.py ~/npv_forge.py ~/net_pulse.py ~/mkzee.py ~/storage/downloads/ 2>/dev/null")
        print(f"\n  {G}{B}✔ All 5 v11.5 scripts backed up to Downloads!{E}")
        input(f"  {C}Press Enter...{E}")
    elif ch == "6": os.system("clear"); break
