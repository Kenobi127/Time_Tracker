⏱️ Windows Time Tracker CLI

A lightweight, background time management application for Windows built in Python. It automatically logs tasks, tracks cumulative breaks, and manages console focus using customizable global hotkeys.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![OS](https://img.shields.io/badge/OS-Windows-0078D6.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
---

## ✨ Features

* **Global Hotkey Control:** Control task tracking system-wide without manually switching windows.
* **Auto Window Focus & Minimization:** Automatically brings the terminal into focus when input is needed and minimizes it back out of the way when tracking begins.
* **Break Management:** Tracks cumulative break duration separately from active task work time.
* **Interactive Configuration:** Customize keybindings and popup display delays directly on startup.
* **CSV Logging:** Automatically logs task names, timestamps, net duration, break duration, and dates to a clean `task.csv` spreadsheet.

---

## 📁 Project Structure

Python_Time_Manager/
├── assets/                  # App icons and window resources
│   ├── task_icon.ico
│   └── task_iocn.png
├── src/                     # Main source code
│   └── time_tracker.py      # Core application logic
├── task.csv                 # Generated task log
├── run.py                   # One-click launcher with auto-dependency installer
├── LICENSE                  # PolyForm Noncommercial 1.0.0
├── .gitignore               # Cache and log exclusion settings
└── README.md                # Documentation

---

## 🚀 Getting Started

### Prerequisites

* Windows 10 or 11
* Python 3.8 or higher

### Running the Application

No manual installation required! `run.py` automatically checks and installs any missing dependencies on startup.

* **Option 1 (Quick Launch):** Double-click `run.py` from File Explorer.
* **Option 2 (Terminal):** From the root directory, run:

python run.py

When launched, choose whether to customize your keybindings and terminal delay, or press **Enter** to continue with default settings.
---

## ⌨️ Default Controls

* **`F8` — Start Task:** Restores terminal, prompts for the new task name, starts tracking, and minimizes the window.
* **`F9` — End Task:** Restores terminal, finishes active session, logs data to `task.csv`, and minimizes the window.
* **`F10` — Toggle Break:** Pauses active task tracking and logs break duration until pressed again.

---

## Author

**Mateo Lopez Moncaleano**'