#!/usr/bin/env python3
"""
Alarm Clock CLI - Python terminal-based alarm manager
Author: Ayush Supath
"""

import json
import os
import sys
import time
import threading
from datetime import datetime, timedelta
from pathlib import Path

# ─── Constants ────────────────────────────────────────────────────────────────

DATA_FILE = Path.home() / ".alarm_clock_data.json"
SNOOZE_MINUTES = 5
CHECK_INTERVAL = 10  # seconds between alarm checks

# ─── ANSI Colors ──────────────────────────────────────────────────────────────

class Color:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"

def colored(text, color):
    return f"{color}{text}{Color.RESET}"

# ─── Persistence ──────────────────────────────────────────────────────────────

def load_alarms() -> list:
    """Load alarms from JSON file."""
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_alarms(alarms: list) -> None:
    """Persist alarms to JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(alarms, f, indent=2)


# ─── Alarm Sound ──────────────────────────────────────────────────────────────

def play_sound() -> None:
    """Play a beep sound cross-platform."""
    try:
        if sys.platform == "win32":
            import winsound
            for _ in range(5):
                winsound.Beep(1000, 500)
                time.sleep(0.2)
        elif sys.platform == "darwin":
            os.system("afplay /System/Library/Sounds/Glass.aiff 2>/dev/null || echo -e '\\a'")
        else:
            # Linux: try paplay, aplay, or terminal bell fallback
            ret = os.system("paplay /usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga 2>/dev/null")
            if ret != 0:
                ret = os.system("aplay /usr/share/sounds/alsa/Front_Center.wav 2>/dev/null")
            if ret != 0:
                for _ in range(5):
                    print("\a", end="", flush=True)
                    time.sleep(0.4)
    except Exception:
        print("\a", end="", flush=True)


# ─── Display Helpers ──────────────────────────────────────────────────────────

def clear_screen():
    os.system("cls" if sys.platform == "win32" else "clear")


def print_banner():
    banner = r"""
  ___  _                       ___ _         _    
 / _ \| |                     / __| |___  __| |__ 
| (_) | |__  ____ ___  __ _ | (__| / _ \/ _| / / 
 \__\_|____|/ _  |___|/ _` | \___|_\___/\__|_\_\ 
             \__,_|   \__,_|  Python CLI Alarm     
"""
    print(colored(banner, Color.CYAN))


def print_menu():
    print(colored("─" * 42, Color.BLUE))
    print(colored("  MENU", Color.BOLD))
    print(colored("─" * 42, Color.BLUE))
    print(f"  {colored('[1]', Color.GREEN)} Set New Alarm")
    print(f"  {colored('[2]', Color.GREEN)} View All Alarms")
    print(f"  {colored('[3]', Color.GREEN)} Delete an Alarm")
    print(f"  {colored('[4]', Color.GREEN)} Toggle Alarm On/Off")
    print(f"  {colored('[5]', Color.YELLOW)} Start Monitoring (run alarms)")
    print(f"  {colored('[6]', Color.RED)} Exit")
    print(colored("─" * 42, Color.BLUE))


def format_alarm(alarm: dict, index: int) -> str:
    status = colored("ON ", Color.GREEN) if alarm["enabled"] else colored("OFF", Color.RED)
    name = alarm.get("name", "Alarm")
    time_str = alarm["time"]
    days = ", ".join(alarm.get("days", ["one-time"])) if alarm.get("days") else "one-time"
    return f"  [{index+1}] [{status}] {colored(time_str, Color.YELLOW)} | {colored(name, Color.BOLD)} | {colored(days, Color.CYAN)}"


# ─── Alarm CRUD ───────────────────────────────────────────────────────────────

def set_alarm(alarms: list) -> list:
    print(colored("\n── Set New Alarm ──", Color.BOLD))

    # Get time
    while True:
        time_input = input("  Enter time (HH:MM, 24hr format): ").strip()
        try:
            alarm_time = datetime.strptime(time_input, "%H:%M")
            break
        except ValueError:
            print(colored("  ✗ Invalid format. Use HH:MM (e.g. 07:30)", Color.RED))

    # Get name
    name = input("  Alarm label (press Enter to skip): ").strip() or "Alarm"

    # Recurring?
    recur = input("  Recurring? (y/n): ").strip().lower()
    days = []
    if recur == "y":
        print("  Days: Mon Tue Wed Thu Fri Sat Sun")
        day_input = input("  Enter day abbreviations separated by space (e.g. Mon Wed Fri): ").strip()
        valid_days = {"Mon","Tue","Wed","Thu","Fri","Sat","Sun"}
        days = [d.capitalize() for d in day_input.split() if d.capitalize() in valid_days]
        if not days:
            print(colored("  No valid days entered — setting as one-time.", Color.YELLOW))

    alarm = {
        "id": int(time.time() * 1000),
        "time": alarm_time.strftime("%H:%M"),
        "name": name,
        "days": days,
        "enabled": True,
        "snoozed_until": None,
    }
    alarms.append(alarm)
    save_alarms(alarms)
    print(colored(f"\n  ✓ Alarm '{name}' set for {alarm['time']}", Color.GREEN))
    return alarms


def view_alarms(alarms: list) -> None:
    print(colored("\n── Your Alarms ──", Color.BOLD))
    if not alarms:
        print(colored("  No alarms set yet.", Color.YELLOW))
        return
    for i, alarm in enumerate(alarms):
        print(format_alarm(alarm, i))
    print()


def delete_alarm(alarms: list) -> list:
    view_alarms(alarms)
    if not alarms:
        return alarms
    try:
        idx = int(input("  Enter alarm number to delete: ")) - 1
        if 0 <= idx < len(alarms):
            removed = alarms.pop(idx)
            save_alarms(alarms)
            print(colored(f"  ✓ Deleted alarm '{removed['name']}'", Color.GREEN))
        else:
            print(colored("  ✗ Invalid number.", Color.RED))
    except ValueError:
        print(colored("  ✗ Please enter a valid number.", Color.RED))
    return alarms


def toggle_alarm(alarms: list) -> list:
    view_alarms(alarms)
    if not alarms:
        return alarms
    try:
        idx = int(input("  Enter alarm number to toggle: ")) - 1
        if 0 <= idx < len(alarms):
            alarms[idx]["enabled"] = not alarms[idx]["enabled"]
            state = "enabled" if alarms[idx]["enabled"] else "disabled"
            save_alarms(alarms)
            print(colored(f"  ✓ Alarm '{alarms[idx]['name']}' {state}.", Color.GREEN))
        else:
            print(colored("  ✗ Invalid number.", Color.RED))
    except ValueError:
        print(colored("  ✗ Please enter a valid number.", Color.RED))
    return alarms


# ─── Monitoring ───────────────────────────────────────────────────────────────

def should_trigger(alarm: dict, now: datetime) -> bool:
    """Check if an alarm should fire right now."""
    if not alarm["enabled"]:
        return False

    # Check snooze
    if alarm.get("snoozed_until"):
        snooze_dt = datetime.fromisoformat(alarm["snoozed_until"])
        if now < snooze_dt:
            return False
        else:
            alarm["snoozed_until"] = None  # snooze expired

    alarm_hhmm = now.strftime("%H:%M")
    if alarm["time"] != alarm_hhmm:
        return False

    # Check day for recurring alarms
    if alarm.get("days"):
        day_abbr = now.strftime("%a")  # Mon, Tue ...
        return day_abbr in alarm["days"]

    return True


def trigger_alarm(alarm: dict, alarms: list) -> list:
    """Handle a triggered alarm — ring, then ask user what to do."""
    print(colored("\n" + "═" * 42, Color.RED))
    print(colored(f"  🔔 ALARM: {alarm['name']} — {alarm['time']}", Color.BOLD + Color.RED))
    print(colored("═" * 42, Color.RED))

    # Ring in a separate thread so we can still read input
    stop_ring = threading.Event()

    def ring():
        while not stop_ring.is_set():
            play_sound()
            time.sleep(1)

    ring_thread = threading.Thread(target=ring, daemon=True)
    ring_thread.start()

    print(f"\n  {colored('[d]', Color.GREEN)} Dismiss   {colored('[s]', Color.YELLOW)} Snooze {SNOOZE_MINUTES}min")
    choice = input("  Your choice: ").strip().lower()
    stop_ring.set()
    ring_thread.join(timeout=2)

    if choice == "s":
        snooze_until = datetime.now() + timedelta(minutes=SNOOZE_MINUTES)
        alarm["snoozed_until"] = snooze_until.isoformat()
        print(colored(f"  💤 Snoozed until {snooze_until.strftime('%H:%M')}", Color.YELLOW))
    else:
        # For one-time alarms, disable after dismiss
        if not alarm.get("days"):
            alarm["enabled"] = False
            print(colored("  ✓ One-time alarm dismissed and disabled.", Color.GREEN))
        else:
            alarm["snoozed_until"] = None
            print(colored("  ✓ Alarm dismissed.", Color.GREEN))

    save_alarms(alarms)
    return alarms


def monitor_alarms() -> None:
    """Main monitoring loop — checks alarms every CHECK_INTERVAL seconds."""
    print(colored("\n  ▶ Monitoring started. Press Ctrl+C to stop.\n", Color.GREEN))
    alarms = load_alarms()
    triggered_this_minute: set = set()

    try:
        while True:
            now = datetime.now()
            current_minute = now.strftime("%Y-%m-%d %H:%M")

            # Reload alarms each cycle to pick up changes
            alarms = load_alarms()

            for alarm in alarms:
                uid = f"{alarm['id']}-{current_minute}"
                if uid in triggered_this_minute:
                    continue
                if should_trigger(alarm, now):
                    triggered_this_minute.add(uid)
                    alarms = trigger_alarm(alarm, alarms)

            # Clean up old triggered keys (only keep current minute)
            triggered_this_minute = {k for k in triggered_this_minute if current_minute in k}

            # Show next alarm info
            enabled = [a for a in alarms if a["enabled"]]
            if enabled:
                next_alarm = min(enabled, key=lambda a: a["time"])
                print(
                    f"\r  {colored('⏰', Color.CYAN)} Next: {colored(next_alarm['name'], Color.BOLD)} "
                    f"@ {colored(next_alarm['time'], Color.YELLOW)} | "
                    f"{colored(now.strftime('%H:%M:%S'), Color.BLUE)}   ",
                    end="",
                    flush=True,
                )
            else:
                print(f"\r  {colored('No active alarms.', Color.YELLOW)} | {now.strftime('%H:%M:%S')}   ", end="", flush=True)

            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        print(colored("\n\n  ■ Monitoring stopped.", Color.RED))


# ─── Main Loop ────────────────────────────────────────────────────────────────

def main():
    alarms = load_alarms()

    while True:
        clear_screen()
        print_banner()
        print(colored(f"  Current time: {colored(datetime.now().strftime('%H:%M:%S  %A, %d %b %Y'), Color.YELLOW)}", Color.BOLD))
        print(colored(f"  Active alarms: {sum(1 for a in alarms if a['enabled'])}/{len(alarms)}\n", Color.CYAN))
        print_menu()

        choice = input("\n  Choose an option: ").strip()

        if choice == "1":
            alarms = set_alarm(alarms)
        elif choice == "2":
            view_alarms(alarms)
        elif choice == "3":
            alarms = delete_alarm(alarms)
        elif choice == "4":
            alarms = toggle_alarm(alarms)
        elif choice == "5":
            monitor_alarms()
            alarms = load_alarms()  # refresh after monitoring
        elif choice == "6":
            print(colored("\n  Goodbye! ⏰\n", Color.CYAN))
            sys.exit(0)
        else:
            print(colored("  ✗ Invalid option. Please choose 1–6.", Color.RED))

        input(colored("\n  Press Enter to continue...", Color.BLUE))


if __name__ == "__main__":
    main()
