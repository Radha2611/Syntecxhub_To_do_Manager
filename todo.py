"""
todo.py — Menu-driven CLI for the To-Do List Manager.
Handles all user input/output. Calls tasks.py for logic, storage.py for I/O.

Run with:  python todo.py
"""

import sys
from storage import load_tasks, save_tasks
from tasks import (
    create_task, mark_done, mark_undone,
    delete_task, filter_tasks, get_stats
)

# ──────────────────────────────────────────────
# Display helpers
# ──────────────────────────────────────────────

RESET  = "\033[0m"
BOLD   = "\033[1m"
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
DIM    = "\033[2m"


def colored(text, *codes):
    return "".join(codes) + text + RESET


def print_header():
    print(colored("\n╔══════════════════════════════╗", CYAN, BOLD))
    print(colored("║        TO-DO MANAGER         ║", CYAN, BOLD))
    print(colored("╚══════════════════════════════╝", CYAN, BOLD))


def print_menu():
    print(f"""
{colored('─── MENU ───────────────────────', DIM)}
  {colored('[1]', CYAN)} View tasks
  {colored('[2]', CYAN)} Add a task
  {colored('[3]', CYAN)} Mark task done / undone
  {colored('[4]', CYAN)} Delete a task
  {colored('[5]', CYAN)} Filter by tag
  {colored('[6]', CYAN)} Show overdue tasks
  {colored('[7]', CYAN)} Stats
  {colored('[0]', CYAN)} Quit
{colored('────────────────────────────────', DIM)}""")


def format_task(task: dict) -> str:
    """Render a single task as a readable line."""
    tid    = colored(f"#{task['id']:<3}", DIM)
    status = colored("✓", GREEN) if task["done"] else colored("○", YELLOW)

    title = task["title"]
    if task["done"]:
        title = colored(title, DIM)

    tags = ""
    if task.get("tags"):
        tags = " " + " ".join(colored(f"[{t}]", CYAN) for t in task["tags"])

    due = ""
    if task.get("due_date"):
        due = colored(f"  due:{task['due_date']}", RED if _is_overdue(task) else DIM)

    return f"  {status} {tid} {title}{tags}{due}"


def _is_overdue(task: dict) -> bool:
    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    return bool(task.get("due_date")) and task["due_date"] < today and not task["done"]


def print_tasks(tasks: list[dict], heading: str = "All Tasks"):
    print(f"\n{colored(f'── {heading} ', BOLD)}{colored('─' * (28 - len(heading)), DIM)}")
    if not tasks:
        print(colored("  (no tasks here)", DIM))
    for t in tasks:
        print(format_task(t))
    print()


# ──────────────────────────────────────────────
# Input helpers
# ──────────────────────────────────────────────

def prompt(msg: str) -> str:
    """Read a line of input, stripping whitespace."""
    try:
        return input(colored(f"  ▶ {msg}: ", CYAN)).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return ""


def prompt_int(msg: str) -> int | None:
    """Read an integer from the user. Returns None on bad input."""
    raw = prompt(msg)
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        print(colored(f"  ✗ '{raw}' is not a valid number.", RED))
        return None


def parse_tags(raw: str) -> list[str]:
    """'work, urgent, home' → ['work', 'urgent', 'home']"""
    if not raw:
        return []
    return [t.strip() for t in raw.split(",") if t.strip()]


# ──────────────────────────────────────────────
# Action handlers (one function per menu option)
# ──────────────────────────────────────────────

def action_view(tasks):
    """View all tasks (pending first, done last)."""
    viewed = filter_tasks(tasks)
    print_tasks(viewed, "All Tasks")


def action_add(tasks):
    """Prompt for task details and create a new task."""
    print(colored("\n  ── Add New Task ──", BOLD))
    title = prompt("Title")
    if not title:
        print(colored("  ✗ Cancelled (no title entered).", RED))
        return

    tags_raw = prompt("Tags (comma-separated, or press Enter to skip)")
    tags = parse_tags(tags_raw)

    due = prompt("Due date (YYYY-MM-DD, or press Enter to skip)")
    if due == "":
        due = None

    try:
        task = create_task(tasks, title, tags=tags, due_date=due)
        save_tasks(tasks)
        print(colored(f"\n  \u2713 Task #{task['id']} added: \u201c{task['title']}\u201d", GREEN))
    except ValueError as e:
        print(colored(f"  ✗ {e}", RED))


def action_toggle(tasks):
    """Mark a task done or undo it."""
    viewed = filter_tasks(tasks)
    print_tasks(viewed, "All Tasks")
    task_id = prompt_int("Enter task ID to toggle")
    if task_id is None:
        return

    try:
        # Find current state
        task = next(t for t in tasks if t["id"] == task_id)
        if task["done"]:
            mark_undone(tasks, task_id)
            save_tasks(tasks)
            print(colored(f"  ↩ Task #{task_id} marked as pending.", YELLOW))
        else:
            mark_done(tasks, task_id)
            save_tasks(tasks)
            print(colored(f"  ✓ Task #{task_id} marked as done!", GREEN))
    except (ValueError, StopIteration) as e:
        print(colored(f"  ✗ {e}", RED))


def action_delete(tasks):
    """Delete a task by ID."""
    viewed = filter_tasks(tasks)
    print_tasks(viewed, "All Tasks")
    task_id = prompt_int("Enter task ID to delete")
    if task_id is None:
        return

    try:
        # Find task first to show its title for confirmation
        task = next(t for t in tasks if t["id"] == task_id)
        confirm = prompt(f"Delete \"{task['title']}\"? (y/N)").lower()
        if confirm != "y":
            print(colored("  ↩ Cancelled.", DIM))
            return
        delete_task(tasks, task_id)
        save_tasks(tasks)
        print(colored(f"  ✓ Task #{task_id} deleted.", GREEN))
    except (ValueError, StopIteration) as e:
        print(colored(f"  ✗ {e}", RED))


def action_filter_by_tag(tasks):
    """Show tasks filtered by a tag."""
    tag = prompt("Enter tag to filter by")
    if not tag:
        return
    filtered = filter_tasks(tasks, tag=tag)
    print_tasks(filtered, f"Tasks tagged [{tag}]")


def action_overdue(tasks):
    """Show overdue pending tasks."""
    overdue = filter_tasks(tasks, overdue_only=True)
    print_tasks(overdue, "Overdue Tasks")


def action_stats(tasks):
    """Print summary statistics."""
    s = get_stats(tasks)
    print(f"""
{colored('  ── Stats ─────────────────────', BOLD)}
  Total:    {colored(str(s['total']), CYAN)}
  Pending:  {colored(str(s['pending']), YELLOW)}
  Done:     {colored(str(s['done']), GREEN)}
  Overdue:  {colored(str(s['overdue']), RED)}
""")


# ──────────────────────────────────────────────
# Main loop
# ──────────────────────────────────────────────

ACTION_MAP = {
    "1": action_view,
    "2": action_add,
    "3": action_toggle,
    "4": action_delete,
    "5": action_filter_by_tag,
    "6": action_overdue,
    "7": action_stats,
}


def main():
    print_header()

    # Load tasks from disk (or start fresh)
    try:
        tasks = load_tasks()
        print(colored(f"  Loaded {len(tasks)} task(s).\n", DIM))
    except RuntimeError as e:
        print(colored(f"  ✗ Error loading tasks: {e}", RED))
        sys.exit(1)

    while True:
        print_menu()
        choice = prompt("Your choice").strip()

        if choice == "0":
            print(colored("\n  Bye! Tasks saved. 👋\n", GREEN))
            break
        elif choice in ACTION_MAP:
            try:
                ACTION_MAP[choice](tasks)
            except RuntimeError as e:
                # Save failures etc.
                print(colored(f"\n  ✗ Error: {e}", RED))
        else:
            print(colored("  ✗ Invalid option. Enter 0–7.", RED))


if __name__ == "__main__":
    main()
