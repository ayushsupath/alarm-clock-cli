# Alarm Clock CLI

A Python terminal-based alarm clock with support for multiple alarms, snooze, recurring schedules, and persistent storage — built as a 30-minute engineering exercise for Better.

---

##  AI-Assisted Design Process (Transparency)

Before writing a single line of code, I used AI to:

### 1. Requirements Refinement
Starting from a vague spec ("build an alarm clock CLI"), I asked AI to help define a minimal but meaningful feature set:

| Decision | Choice | Rationale |
|---|---|---|
| Multiple alarms? | Yes | Real-world expectation; trivial to implement with a list |
| Persistence? |  JSON file | No DB allowed, but state must survive restarts |
| Recurring alarms? |  Optional | Adds value; controlled scope with day-of-week selection |
| Snooze? |  Yes | Standard UX expectation |
| Sound? |  Cross-platform | Platform-specific with graceful fallback to `\a` bell |
| Web UI / React? |  No | Explicitly excluded by spec |
| argparse vs interactive menu? | Interactive menu | Better UX for an alarm that runs continuously |

### 2. Architecture Design
AI helped me reason through concurrency: the alarm sound plays in a `daemon thread` so the main thread can still read user input (dismiss/snooze) without blocking.

### 3. Implementation Review
After generating code, I validated:
- Does snooze correctly update the `snoozed_until` timestamp?
- Are one-time alarms disabled after dismiss (not deleted, to let user re-enable)?
- Does the monitor loop reload from disk to pick up external changes?
- Is the trigger dedup logic (`triggered_this_minute` set) correct across the minute boundary?

---

## 🚀 Quick Start

### Requirements
- Python 3.8+
- No external packages required (stdlib only)

### Run
```bash
python alarm_clock.py
```

### Optional: Make executable (Linux/macOS)
```bash
chmod +x alarm_clock.py
./alarm_clock.py
```

---

## 📋 Features

- **Set alarms** — by HH:MM (24hr), with a custom label
- **Recurring alarms** — choose specific days of the week (Mon–Sun)
- **One-time alarms** — auto-disabled after dismissal
- **Snooze** — 5-minute snooze with timestamp-based tracking
- **Toggle on/off** — without deleting the alarm
- **Delete alarms** — clean removal from storage
- **Persistent storage** — alarms saved to `~/.alarm_clock_data.json`
- **Cross-platform sound** — `winsound` (Windows), `afplay` (macOS), `paplay`/`aplay` (Linux), terminal bell fallback
- **Live monitoring display** — shows current time and next alarm in the terminal

---

## 🗂️ Project Structure

```
alarm_clock/
├── alarm_clock.py     # Entire application (single-file, no dependencies)
└── README.md
```

Data is stored at: `~/.alarm_clock_data.json`

---

##  Engineering Decisions

**Why a single file?**  
30-minute scope. Single-file is easier to read, review, and submit. Clean separation of concerns is maintained through functions and sections within the file.

**Why threading for sound?**  
Without a thread, `input()` would block while sound plays. The daemon thread rings continuously until the user responds, then is stopped via a `threading.Event`.

**Why reload alarms from disk each monitoring cycle?**  
Allows the user to add/toggle/delete alarms from another terminal session while monitoring is running. Keeps monitoring and editing decoupled.

**Why JSON over CSV/SQLite?**  
JSON maps naturally to Python dicts, supports nested structures (like the `days` list), and requires zero external dependencies. SQLite would be overkill; CSV would require custom serialization for lists.

**Why `CHECK_INTERVAL = 10` seconds?**  
Balances CPU usage vs. responsiveness. Alarm fires within 10 seconds of its set time — acceptable precision for a clock app without requiring a tight busy-loop.

---

##  How to Test

1. Set an alarm 1–2 minutes from now
2. Choose option `5` (Start Monitoring)
3. Wait for it to trigger — you'll hear a sound and see the alert
4. Test snooze by pressing `s`, confirm it re-triggers after 5 minutes
5. Check `~/.alarm_clock_data.json` to verify persistence

---

## Author

**Ayush Supath** — Full Stack Developer  
Built for the Better Senior Software Engineer assignment
