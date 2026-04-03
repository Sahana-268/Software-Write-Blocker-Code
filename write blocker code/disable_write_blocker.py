"""
SOFTWARE WRITE BLOCKER - DISABLE SCRIPT
Windows 11 | Registry-Based Protection
Run as Administrator: Right-click > Run as Administrator
"""

import sys
import ctypes
import winreg

# ── Windows Console Color API ─────────────────────────────────────────────────
STD_OUTPUT_HANDLE = -11
hConsole = ctypes.windll.kernel32.GetStdHandle(STD_OUTPUT_HANDLE)

# Windows console color codes
COLOR_WHITE        = 0x0007
COLOR_GREEN        = 0x000A
COLOR_CYAN         = 0x000B
COLOR_RED          = 0x000C
COLOR_YELLOW       = 0x000E
COLOR_BRIGHT_WHITE = 0x000F

def set_color(color):
    ctypes.windll.kernel32.SetConsoleTextAttribute(hConsole, color)

def reset_color():
    ctypes.windll.kernel32.SetConsoleTextAttribute(hConsole, COLOR_WHITE)

def cprint(text, color, end="\n"):
    set_color(color)
    print(text, end=end)
    reset_color()

# ── Registry Settings ─────────────────────────────────────────────────────────
REG_PATH      = r"SYSTEM\CurrentControlSet\Control\StorageDevicePolicies"
REG_KEY       = "WriteProtect"
DISABLE_VALUE = 0


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def get_current_value():
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, REG_PATH) as key:
            value, _ = winreg.QueryValueEx(key, REG_KEY)
            return value
    except FileNotFoundError:
        return None
    except Exception:
        return None


def disable_write_blocker():
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            REG_PATH,
            0,
            winreg.KEY_SET_VALUE
        ) as key:
            winreg.SetValueEx(key, REG_KEY, 0, winreg.REG_DWORD, DISABLE_VALUE)
    except FileNotFoundError:
        cprint("[INFO] StorageDevicePolicies key not found.", COLOR_YELLOW)
        cprint("       Write protection was never enabled - drives are already writable.", COLOR_GREEN)
        return
    except PermissionError:
        cprint("[ERROR] Permission denied. Please run as Administrator.", COLOR_RED)
        sys.exit(1)


def confirm_action():
    cprint("[WARNING] You are about to DISABLE write protection.", COLOR_YELLOW)
    cprint("          Connected drives will become WRITABLE again.", COLOR_YELLOW)
    print()
    answer = input("  Type  YES  to continue, or anything else to cancel: ").strip().upper()
    return answer == "YES"


def main():
    # Banner
    cprint("", COLOR_YELLOW)
    cprint("╔══════════════════════════════════════════════════════════╗", COLOR_YELLOW)
    cprint("║         SOFTWARE WRITE BLOCKER  --  DISABLE              ║", COLOR_YELLOW)
    cprint("║         Windows 11 | Registry-Based Protection           ║", COLOR_YELLOW)
    cprint("╚══════════════════════════════════════════════════════════╝", COLOR_YELLOW)
    print()

    # Admin check
    if not is_admin():
        cprint("[!] ERROR: Administrator privileges required.", COLOR_RED)
        cprint("    Right-click the script and choose Run as Administrator.", COLOR_YELLOW)
        print()
        input("Press Enter to exit...")
        sys.exit(1)

    cprint("[*] Checking current write-protect status...", COLOR_CYAN)
    print()

    current = get_current_value()

    if current is None:
        cprint("[INFO] WriteProtect key not found - drives are already writable.", COLOR_GREEN)
        cprint("       Nothing to disable.", COLOR_GREEN)
        print()
        input("Press Enter to exit...")
        return
    elif current == 0:
        cprint("[INFO] Write blocker is ALREADY DISABLED (WriteProtect = 0).", COLOR_GREEN)
        cprint("       Drives are already writable. No changes needed.", COLOR_GREEN)
        print()
        input("Press Enter to exit...")
        return
    else:
        cprint(f"[ACTIVE] Write blocker is currently ENABLED (WriteProtect = {current}).", COLOR_RED)

    print()
    if not confirm_action():
        print()
        cprint("[CANCELLED] No changes were made. Write blocker remains active.", COLOR_YELLOW)
        print()
        input("Press Enter to exit...")
        return

    print()
    cprint("[*] Disabling write blocker...", COLOR_CYAN)
    disable_write_blocker()

    # Verify
    verified = get_current_value()
    if verified == 0 or verified is None:
        print()
        cprint("[OK] SUCCESS - Write Blocker is now DISABLED.", COLOR_GREEN)
        print()
        cprint("  Registry path : HKLM\\" + REG_PATH, COLOR_BRIGHT_WHITE)
        cprint("  Value name    : " + REG_KEY, COLOR_BRIGHT_WHITE)
        cprint("  Value set to  : 0  (Writable)", COLOR_BRIGHT_WHITE)
        print()
        cprint("  What this means:", COLOR_YELLOW)
        print("    USB / removable drives are now WRITABLE again.")
        print("    Normal read and write operations are restored.")
        print("    Files can be created, modified, or deleted on drives.")
        print()
        cprint("  To re-enable protection:", COLOR_YELLOW)
        print("    Run  enable_write_blocker.py  as Administrator.")
        print()
    else:
        cprint("[FAILED] Could not verify the registry change.", COLOR_RED)
        print("    Try running the script again as Administrator.")

    input("Press Enter to exit...")


if __name__ == "__main__":
    if sys.platform != "win32":
        print("This script is for Windows only.")
        sys.exit(1)
    main()
