import csv
from datetime import datetime, timedelta
import msvcrt
import os
from pathlib import Path
import queue
import sys
import time

from pynput import keyboard
import pygetwindow as gw

# Paths
if getattr(sys, "frozen", False):
    # Use the folder of the .exe
    BASE_DIR = Path(sys.executable).parent
else:
    # Use the project folder
    BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = BASE_DIR / "task.csv"

TIME_FORMAT = "%H:%M:%S"


class TimeTracker:
    def __init__(self):
        # Capture terminal window handle once on launch
        self.target_window = gw.getActiveWindow()
        self.events = queue.Queue()

        # Default values
        self.start_hotkey = "f8"
        self.end_hotkey = "f9"
        self.break_hotkey = "f10"
        self.delay_time = 2.0

        # Application state
        self.running_task = False
        self.running_break = False
        self.task_name = ""

        self.task_start_time = None
        self.task_end_time = None
        self.break_start_time = None
        self.total_break_time = timedelta(0)

        if not CSV_FILE.exists():
            with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as file:
                csv.writer(file).writerow([
                    "Name",
                    "Start Time",
                    "End Time",
                    "Total Time",
                    "Break Time",
                    "Date",
                ])

    def get_valid_hotkey(self, prompt, used_keys=()):
        """Ensures the user inputs a single character or an F-key (f1-f12) that is not used yet."""
        while True:
            key = input(prompt).strip().lower()
            if key in used_keys:
                print(f"'{key}' is already used for another action.")
                continue
            if len(key) == 1 or (key.startswith("f") and key[1:].isdigit() and 1 <= int(key[1:]) <= 12):
                return key
            print(f"'{key}' is invalid for single-key listening. Use a single character or F-key (e.g., f8, a).")

    def update_settings(self):
        """Prompts user to configure keybindings and popup delay."""
        while True:
            key = self.get_valid_hotkey("Enter START hotkey (e.g., f8, a, m): ")
            print(f"START hotkey set to: {key}")
            if input("Enter Y to save: ").upper() == "Y":
                self.start_hotkey = key
                break

        while True:
            key = self.get_valid_hotkey("Enter STOP hotkey (e.g., f9, b, k): ", [self.start_hotkey])
            print(f"END hotkey set to: {key}")
            if input("Enter Y to save: ").upper() == "Y":
                self.end_hotkey = key
                break

        while True:
            key = self.get_valid_hotkey("Enter BREAK hotkey (e.g., f10, c, l): ", [self.start_hotkey, self.end_hotkey])
            print(f"BREAK hotkey set to: {key}")
            if input("Enter Y to save: ").upper() == "Y":
                self.break_hotkey = key
                break

        while True:
            try:
                val = float(input("Enter how many seconds you want the terminal to pop up: "))
                if not 0 <= val <= 60:
                    print("Please enter a number from 0 to 60.")
                    continue
                self.delay_time = val
                print(f"Delay time set to: {self.delay_time} seconds")
                if input("Enter Y to save: ").upper() == "Y":
                    break
            except ValueError:
                print("Please enter a valid number.")

    def minimize(self):
        if self.target_window:
            try:
                self.target_window.minimize()
            except Exception:
                pass

    def restore(self):
        if self.target_window:
            try:
                if self.target_window.isMinimized:
                    self.target_window.restore()
                self.target_window.activate()
                time.sleep(0.1)
            except Exception:
                pass

    def flush_input_buffer(self):
        """Clears keypresses that occurred while terminal was minimized."""
        while msvcrt.kbhit():
            msvcrt.getch()

    def clear_events(self):
        """Ignores hotkeys pressed while typing, so a task name can't trigger them."""
        while not self.events.empty():
            self.events.get()

    def save_task(self):
        """Calculates total durations and writes to CSV."""
        # Total time without the breaks
        net_time = self.task_end_time - self.task_start_time - self.total_break_time
        total_task_time = timedelta(seconds=int(net_time.total_seconds()))
        formatted_break_time = timedelta(seconds=int(self.total_break_time.total_seconds()))
        date_str = self.task_start_time.strftime("%Y-%m-%d")

        while True:
            try:
                with open(CSV_FILE, "a", newline="", encoding="utf-8") as file:
                    csv.writer(file).writerow([
                        self.task_name,
                        self.task_start_time.strftime(TIME_FORMAT),
                        self.task_end_time.strftime(TIME_FORMAT),
                        str(total_task_time),
                        str(formatted_break_time),
                        date_str,
                    ])
                break
            except PermissionError:
                # Excel locks the file while it is open
                input(f"Can't save because {CSV_FILE.name} is open. Close it and press Enter: ")

        now_str = datetime.now().strftime(TIME_FORMAT)
        print(f"{now_str}: Task '{self.task_name}' saved! Total: {total_task_time}, Break: {formatted_break_time}")
        self.total_break_time = timedelta(0)

    def start_task(self):
        self.restore()
        now_str = datetime.now().strftime(TIME_FORMAT)

        if self.running_task:
            print(f"{now_str}: Task running, press {self.end_hotkey} first to end task.")
            time.sleep(self.delay_time)
            self.minimize()
            return

        self.flush_input_buffer()
        self.task_name = input(f"{now_str}: Enter new task name: ").strip()
        self.clear_events()
        self.task_start_time = datetime.now()
        self.running_task = True
        print(f"{self.task_start_time.strftime(TIME_FORMAT)}: New task '{self.task_name}' started.")
        self.minimize()

    def finish_task(self):
        """Ends the running task (and its break) and saves it."""
        self.task_end_time = datetime.now()
        # End the break if there is one running
        if self.running_break:
            self.total_break_time += self.task_end_time - self.break_start_time
            self.running_break = False
        self.save_task()
        self.running_task = False

    def end_task(self):
        self.restore()
        now_str = datetime.now().strftime(TIME_FORMAT)

        if not self.running_task:
            print(f"{now_str}: No task is currently running. Press {self.start_hotkey} to start a task.")
        else:
            self.finish_task()

        time.sleep(self.delay_time)
        self.minimize()

    def toggle_break(self):
        self.restore()
        now_str = datetime.now().strftime(TIME_FORMAT)

        if not self.running_task:
            print(f"{now_str}: No task running.")
            time.sleep(self.delay_time)
            self.minimize()
            return

        if self.running_break:
            self.stop_break()
        else:
            self.running_break = True
            self.break_start_time = datetime.now()
            print(f"{now_str}: Break started.")
            time.sleep(self.delay_time)
            self.minimize()

    def stop_break(self):
        if self.running_break:
            self.running_break = False
            now = datetime.now()
            self.total_break_time += now - self.break_start_time
            formatted_break = timedelta(seconds=int(self.total_break_time.total_seconds()))
            print(f"{now.strftime(TIME_FORMAT)}: Break stopped, total break: {formatted_break}")
            time.sleep(self.delay_time)
            self.minimize()

    def on_press(self, key):
        """Global key listener to safely signal main thread via Queue."""
        # Convert pynput key to string representation for flexible hotkey comparison
        key_str = ""
        if hasattr(key, "name"):
            key_str = key.name
        elif hasattr(key, "char") and key.char:
            key_str = key.char.lower()

        if key_str == self.start_hotkey:
            self.events.put("start")
        elif key_str == self.end_hotkey:
            self.events.put("end")
        elif key_str == self.break_hotkey:
            self.events.put("break")

    def run(self):
        print(f"CSV file path: {CSV_FILE}")
        print("Do you want to update the hotkeys and delay time of the console?")
        if (input("Y/N or Enter to continue with defaults: ").upper()== "Y"):
            self.update_settings()
            os.system("cls")
            print(f"CSV file path: {CSV_FILE}")

        listener = keyboard.Listener(on_press=self.on_press)
        listener.start()

        print(f"Press {self.start_hotkey} to start, {self.end_hotkey} to end, {self.break_hotkey} to toggle break.")

        while True:
            try:
                event = self.events.get(timeout=0.2)
            except queue.Empty:
                continue

            if event == "start":
                self.start_task()
            elif event == "end":
                self.end_task()
            elif event == "break":
                self.toggle_break()


if __name__ == "__main__":
    app = TimeTracker()
    try:
        app.run()
    except KeyboardInterrupt:
        # Save the running task before closing
        if app.running_task:
            app.finish_task()
        print("\nProgram closed.")