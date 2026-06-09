"""
storage.py — Handles reading and writing tasks to a JSON file.
All disk I/O is isolated here. The rest of the app never touches files directly.
"""

import json
import os

TASKS_FILE = "tasks.json"


def load_tasks() -> list[dict]:
    """
    Read tasks from JSON file.
    Returns an empty list if file doesn't exist yet (first run).
    Raises a clear error if the file is corrupted.
    """
    if not os.path.exists(TASKS_FILE):
        return []  # First run — no file yet, that's fine

    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Safety check: ensure it's a list
            if not isinstance(data, list):
                raise ValueError("tasks.json must contain a JSON array at the top level.")
            return data
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"tasks.json is corrupted and can't be parsed.\n"
            f"Details: {e}\n"
            f"Fix: delete tasks.json and restart, or repair the JSON manually."
        )


def save_tasks(tasks: list[dict]) -> None:
    """
    Write the full task list to JSON file.
    Uses indent=2 for human-readable output.
    Atomic-ish: writes to temp file first, then renames — avoids partial writes.
    """
    tmp_file = TASKS_FILE + ".tmp"
    try:
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
        os.replace(tmp_file, TASKS_FILE)  # Atomic rename on most OS
    except OSError as e:
        raise RuntimeError(f"Failed to save tasks: {e}")
    finally:
        # Clean up temp file if rename failed
        if os.path.exists(tmp_file):
            try:
                os.remove(tmp_file)
            except OSError:
                pass
