To-Do List Manager
Python CLI Project

About
A menu-driven command-line application to manage personal tasks. Users can add, view, delete, and filter tasks with support for tags, due dates, and overdue detection. All data is saved persistently in a local JSON file.
Features
•	Add tasks with optional tags and due dates
•	Mark tasks as done or pending (toggle)
•	Delete tasks with confirmation prompt
•	Filter tasks by tag
•	View overdue tasks
•	Summary statistics (total, done, pending, overdue)
•	Auto-saves to tasks.json after every change

File Structure
todo.py: UI / Entry point	Shows menu, takes user input, calls other files
tasks.py:	Logic layer	Create, delete, filter, mark done, get stats
storage.py:	File I/O layer	Read/write tasks to tasks.json on disk
tasks.json:	Data file	Auto-generated; stores all tasks as a JSON array

How to Run
1. Make sure Python 3 is installed.
2. Place all three files (todo.py, tasks.py, storage.py) in the same folder.
3. Open terminal in that folder and run:
    python todo.py


