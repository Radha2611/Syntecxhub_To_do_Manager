"""
tasks.py — Pure logic for creating, updating, and filtering tasks.
No file I/O here. No print statements. Just data in, data out.
"""

from datetime import datetime


# ──────────────────────────────────────────────
# Task structure (a task is just a dict):
# {
#   "id":       int,         unique auto-increment
#   "title":    str,         the task description
#   "done":     bool,        completion status
#   "tags":     list[str],   optional labels e.g. ["work", "urgent"]
#   "due_date": str | None,  optional due date as "YYYY-MM-DD"
#   "created":  str,         ISO timestamp of creation
# }
# ──────────────────────────────────────────────


def _next_id(tasks: list[dict]) -> int:
    """Generate next unique ID (max existing ID + 1, or 1 if empty)."""
    if not tasks:
        return 1
    return max(t["id"] for t in tasks) + 1


def create_task(tasks: list[dict], title: str,
                tags: list[str] = None,
                due_date: str = None) -> dict:
    """
    Build a new task dict and append it to the task list.
    Returns the new task.
    """
    title = title.strip()
    if not title:
        raise ValueError("Task title cannot be empty.")

    if due_date:
        _validate_date(due_date)  # Will raise ValueError if bad format

    task = {
        "id":       _next_id(tasks),
        "title":    title,
        "done":     False,
        "tags":     [t.strip().lower() for t in (tags or []) if t.strip()],
        "due_date": due_date,
        "created":  datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    tasks.append(task)
    return task


def mark_done(tasks: list[dict], task_id: int) -> dict:
    """Mark a task as done by ID. Raises ValueError if ID not found."""
    task = _find_by_id(tasks, task_id)
    task["done"] = True
    return task


def mark_undone(tasks: list[dict], task_id: int) -> dict:
    """Unmark a completed task. Raises ValueError if ID not found."""
    task = _find_by_id(tasks, task_id)
    task["done"] = False
    return task


def delete_task(tasks: list[dict], task_id: int) -> dict:
    """
    Remove a task by ID.
    Returns the deleted task. Raises ValueError if not found.
    """
    task = _find_by_id(tasks, task_id)
    tasks.remove(task)
    return task


def filter_tasks(tasks: list[dict],
                 show_done: bool = True,
                 tag: str = None,
                 overdue_only: bool = False) -> list[dict]:
    """
    Return a filtered + sorted view of tasks.
    - show_done=False  → hide completed tasks
    - tag="work"       → only tasks with that tag
    - overdue_only=True → only tasks past due date and not done
    """
    result = tasks[:]

    if not show_done:
        result = [t for t in result if not t["done"]]

    if tag:
        tag = tag.strip().lower()
        result = [t for t in result if tag in t.get("tags", [])]

    if overdue_only:
        today = datetime.now().strftime("%Y-%m-%d")
        result = [
            t for t in result
            if t.get("due_date") and t["due_date"] < today and not t["done"]
        ]

    # Sort: pending first, then done; within each group sort by due_date then id
    def sort_key(t):
        due = t.get("due_date") or "9999-12-31"
        return (t["done"], due, t["id"])

    return sorted(result, key=sort_key)


def get_stats(tasks: list[dict]) -> dict:
    """Return a summary dict: total, done, pending, overdue count."""
    today = datetime.now().strftime("%Y-%m-%d")
    total   = len(tasks)
    done    = sum(1 for t in tasks if t["done"])
    pending = total - done
    overdue = sum(
        1 for t in tasks
        if t.get("due_date") and t["due_date"] < today and not t["done"]
    )
    return {"total": total, "done": done, "pending": pending, "overdue": overdue}


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────

def _find_by_id(tasks: list[dict], task_id: int) -> dict:
    for t in tasks:
        if t["id"] == task_id:
            return t
    raise ValueError(f"No task found with ID {task_id}.")


def _validate_date(date_str: str) -> None:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise ValueError(f"Invalid date '{date_str}'. Use YYYY-MM-DD format (e.g. 2025-12-31).")
