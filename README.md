# Time Tracker

A Windows program written in Python that keeps track of the time I spend on each
task. It runs in a terminal and is controlled with global hotkeys, so tasks and
breaks can be started and stopped from any window. Every task is saved in a CSV
file.

## Controls

| Key | Action |
|-----|--------|
| `F8` | Start a task. The terminal opens to ask for its name and then minimizes |
| `F9` | End the task and save it |
| `F10` | Start or stop a break |
| `Ctrl+C` | Close the program from the terminal. If a task is running, it is saved first |

The first three keys can be changed when the program starts. Each one can be a
single character or a key from `F1` to `F12`, and two actions can't use the same key.

## How it works

- **Hotkeys:** `pynput` listens to the keyboard in a separate thread, so the hotkeys
  work in any window.
- **Queue:** when a hotkey is pressed, the listener only adds an event to a queue.
  The main loop takes the events one by one, so two actions never run at the same
  time.
- **Window:** `pygetwindow` saves the terminal window when the program starts, to
  bring it back and minimize it later.

## Example output

```
Press f8 to start, f9 to end, f10 to toggle break.
15:54:05: Enter new task name: Write report
15:54:05: New task 'Write report' started.
15:54:09: Break started.
15:54:14: Break stopped, total break: 0:00:05
15:54:20: Task 'Write report' saved! Total: 0:00:10, Break: 0:00:05
```

Each task is a row in `task.csv`, which is created in the project folder:

| Name | Start Time | End Time | Total Time | Break Time | Date |
|------|------------|----------|------------|------------|------|
| Write report | 15:54:05 | 15:54:20 | 0:00:10 | 0:00:05 | 2026-12-22 |

The total time doesn't include the breaks. If the file is open in Excel when a task
ends, the program asks to close it, so the task is not lost.

## Running

You need Windows 10 or 11 and Python 3.8 or higher. Double-click `run.py`, or run it
from the project folder:

```
python run.py
```

The first time, it creates a virtual environment and installs the dependencies.

When it starts, the program asks if you want to change the hotkeys and how many
seconds the terminal stays open. Press Enter to use the defaults.

## Project structure

```
run.py              creates the virtual environment and starts the program
src/
  time_tracker.py   the time tracker
assets/             the icon
```

## License

MIT
