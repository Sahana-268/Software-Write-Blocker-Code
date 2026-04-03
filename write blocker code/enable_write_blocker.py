"""
SOFTWARE WRITE BLOCKER - ENABLE SCRIPT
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
COLOR_WHITE       = 0x0007
COLOR_GREEN       = 0x000A
COLOR_CYAN        = 0x000B
COLOR_RED         = 0x000C
COLOR_YELLOW      = 0x000E
COLOR_BRIGHT_WHITE= 0x000F

def set_color(color):
    ctypes.windll.kernel32.SetConsoleTextAttribute(hConsole, color)

def reset_color():
    ctypes.windll.kernel32.SetConsoleTextAttribute(hConsole, COLOR_WHITE)

def cprint(text, color, end="\n"):
    set_color(color)
    print(text, end=end)
    reset_color()

# ── Registry Settings ─────────────────────────────────────────────────────────
REG_PATH     = r"SYSTEM\CurrentControlSet\Control\StorageDevicePolicies"
REG_KEY      = "WriteProtect"
ENABLE_VALUE = 1


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def create_key_if_missing():
    try:
        winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, REG_PATH)
        cprint("[INFO] Registry key created (did not exist).", COLOR_YELLOW)
    except PermissionError:
        cprint("[ERROR] Permission denied. Please run as Administrator.", COLOR_RED)
        sys.exit(1)


def get_current_value():
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, REG_PATH) as key:
            value, _ = winreg.QueryValueEx(key, REG_KEY)
            return value
    except FileNotFoundError:
        return None
    except Exception:
        return None


def enable_write_blocker():
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            REG_PATH,
            0,
            winreg.KEY_SET_VALUE
        ) as key:
            winreg.SetValueEx(key, REG_KEY, 0, winreg.REG_DWORD, ENABLE_VALUE)
    except FileNotFoundError:
        create_key_if_missing()
        enable_write_blocker()
    except PermissionError:
        cprint("[ERROR] Permission denied. Please run as Administrator.", COLOR_RED)
        sys.exit(1)


def main():
    # Banner
    cprint("", COLOR_CYAN)
    cprint("╔══════════════════════════════════════════════════════════╗", COLOR_CYAN)
    cprint("║         SOFTWARE WRITE BLOCKER  --  ENABLE               ║", COLOR_CYAN)
    cprint("║         Windows 11 | Registry-Based Protection           ║", COLOR_CYAN)
    cprint("╚══════════════════════════════════════════════════════════╝", COLOR_CYAN)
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
        cprint("[INFO] WriteProtect key not found. Will create it.", COLOR_YELLOW)
    elif current == 1:
        cprint("[INFO] Write blocker is ALREADY ENABLED (WriteProtect = 1).", COLOR_YELLOW)
        cprint("       No changes needed.", COLOR_GREEN)
        print()
        input("Press Enter to exit...")
        return
    else:
        cprint(f"[INFO] Current value: WriteProtect = {current}  (disabled)", COLOR_YELLOW)

    print()
    cprint("[*] Enabling write blocker...", COLOR_CYAN)
    enable_write_blocker()

    # Verify
    verified = get_current_value()
    if verified == 1:
        print()
        cprint("[OK] SUCCESS - Write Blocker is now ENABLED.", COLOR_GREEN)
        print()
        cprint("  Registry path : HKLM\\" + REG_PATH, COLOR_BRIGHT_WHITE)
        cprint("  Value name    : " + REG_KEY, COLOR_BRIGHT_WHITE)
        cprint("  Value set to  : 1  (Write Protected)", COLOR_BRIGHT_WHITE)
        print()
        cprint("  What this means:", COLOR_YELLOW)
        print("    All USB / removable drives are now READ-ONLY.")
        print("    No data can be written to or deleted from connected drives.")
        print("    Existing data on those drives is protected.")
        print("    Your internal C: drive is NOT affected.")
        print()
        cprint("  To reverse this:", COLOR_YELLOW)
        print("    Run  disable_write_blocker.py  as Administrator.")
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
