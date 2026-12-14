#!/usr/bin/env python3
import hashlib
import json
import os
import platform
import urllib.request

REPO_RAW = "https://raw.githubusercontent.com/senzozwane687-design/MKZEE-Suite-Installer/main"
VAULT_DIR = os.path.expanduser("~/.mkzee_vault")
AUTH_FILE = os.path.join(VAULT_DIR, "mkzee_activated.json")

SUITE_FILES = [
    "mkzee.py",
    "ghost.py",
    "ultimate.py",
    "npv_forge.py",
    "net_pulse.py",
]

RST = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[96m"
GREEN = "\033[92m"
MAGENTA = "\033[95m"
YELLOW = "\033[93m"
PEACH = "\033[38;5;216m"
RED = "\033[91m"


def get_device_id():
    raw = f"{platform.node()}|{os.environ.get('PREFIX', '')}|{os.path.expanduser('~')}"
    h = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12].upper()
    return f"MKZEE-{h}"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str):
    if not os.path.isfile(path):
        return None
    with open(path, "rb") as f:
        return sha256_bytes(f.read())


def ensure_access():
    os.makedirs(VAULT_DIR, exist_ok=True)
    if os.path.isfile(AUTH_FILE):
        return True
    dev_id = get_device_id()
    print(f"\n{MAGENTA}{BOLD}╔════════════════════════════════════════════════════════╗{RST}")
    print(f"{MAGENTA}{BOLD}║ {PEACH}TECH X TOLLS BY MK ZEE ZWANE {CYAN}- MKZEE SUITE INSTALLER   {MAGENTA}║{RST}")
    print(f"{MAGENTA}{BOLD}╚════════════════════════════════════════════════════════╝{RST}")
    print(f"  {BOLD}Your Device ID :{RST} {GREEN}{BOLD}{dev_id}{RST}")
    print(f"  {YELLOW}Send this Device ID to MK zee ZwAnE to get your key.{RST}")
    while True:
        key = input(f"\n{CYAN}Paste Your Key{RST}: ").strip().upper()
        if key.startswith("MKZEE-") and len(key) >= 14:
            with open(AUTH_FILE, "w", encoding="utf-8") as f:
                json.dump({"device_id": dev_id, "key": key}, f)
            return True
        print(f"{RED}[!] Invalid key format. Key must start with MKZEE-{RST}")


def install_suite():
    ensure_access()
    os.makedirs(VAULT_DIR, exist_ok=True)
    ready_count = 0
    downloaded_count = 0
    skipped_count = 0

    print(f"\n{CYAN}[*] Checking MKZEE Suite modules (only missing/updated files download)...{RST}")
    for fn in SUITE_FILES:
        dst = os.path.join(VAULT_DIR, fn)
        url = f"{REPO_RAW}/{fn}"
        local_hash = sha256_file(dst)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
            if not data:
                print(f"  {RED}[!] Empty response for {fn}{RST}")
                continue
            remote_hash = sha256_bytes(data)
            if local_hash == remote_hash:
                os.chmod(dst, 0o755)
                ready_count += 1
                skipped_count += 1
                print(f"  {YELLOW}[=]{RST} {PEACH}{fn}{RST} (up to date, skipped)")
            else:
                with open(dst, "wb") as wf:
                    wf.write(data)
                os.chmod(dst, 0o755)
                ready_count += 1
                downloaded_count += 1
                action = "updated" if local_hash else "downloaded"
                print(f"  {GREEN}[✓]{RST} {PEACH}{fn}{RST} ({action})")
        except Exception as e:
            if local_hash:
                os.chmod(dst, 0o755)
                ready_count += 1
                print(f"  {YELLOW}[!]{RST} {PEACH}{fn}{RST} (offline/error: {e}; keeping local copy)")
            else:
                print(f"  {RED}[!] Failed {fn}: {e}{RST}")

    bashrc = os.path.expanduser("~/.bashrc")
    alias_line = 'alias mkzee="python3 ~/.mkzee_vault/mkzee.py"'
    existing_rc = ""
    if os.path.isfile(bashrc):
        with open(bashrc, "r", encoding="utf-8", errors="ignore") as f:
            existing_rc = f.read()
    if alias_line not in existing_rc:
        with open(bashrc, "a", encoding="utf-8") as f:
            f.write(f"\n{alias_line}\n")

    print(f"\n{GREEN}{BOLD}[✓] MKZEE Suite ready ({ready_count}/{len(SUITE_FILES)} tools): {downloaded_count} downloaded/updated, {skipped_count} skipped.{RST}")
    print(f"  {BOLD}Run anytime :{RST} {YELLOW}mkzee{RST} (or {CYAN}python3 ~/.mkzee_vault/mkzee.py{RST})")


if __name__ == "__main__":
    install_suite()
