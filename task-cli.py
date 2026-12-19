#!/usr/bin/env python3
"""
Task Tracker CLI
A simple command-line app to add, update, delete and track tasks.
Tasks are saved in tasks.json in the folder you run the command from.
Uses only Python's built-in modules (no external libraries).
"""

import json  # read and write the JSON file
import os    # check whether the file exists
import sys   # read the arguments typed on the command line
from datetime import datetime  # timestamps for createdAt / updatedAt

TASKS_FILE = "tasks.json"
VALID_STATUSES = ["todo", "in-progress", "done"]


# ---------- Helpers for the JSON file ----------

def load_tasks():
    """Read tasks from the JSON file. Create an empty list if the file doesn't exist."""
    if not os.path.exists(TASKS_FILE):
        return []
    try:
        with open(TASKS_FILE, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"Error: {TASKS_FILE} is damaged and can't be read. Fix or delete it.")
        sys.exit(1)


def save_tasks(tasks):
    """Write the full list of tasks back to the JSON file."""
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


def now():
    """Current date and time as text, e.g. 2026-12-15T00:30:12."""
    return datetime.now().isoformat(timespec="seconds")


def find_task(tasks, task_id):
    """Return the task with this id, or None if there isn't one."""
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def parse_id(text):
    """Turn the id the user typed into a number, or stop with an error."""
    try:
        return int(text)
    except ValueError:
        print(f"Error: '{text}' is not a valid task ID. Use a number, like 1.")
        sys.exit(1)


# ---------- The commands ----------

def add_task(description):
    if not description.strip():
        print("Error: The task description can't be empty.")
        sys.exit(1)
    tasks = load_tasks()
    # New ID = highest existing ID + 1 (so IDs never repeat after a delete)
    new_id = max((t["id"] for t in tasks), default=0) + 1
    timestamp = now()
    tasks.append({
        "id": new_id,
        "description": description,
        "status": "todo",
        "createdAt": timestamp,
        "updatedAt": timestamp,
    })
    save_tasks(tasks)
    print(f"Task added successfully (ID: {new_id})")


def update_task(task_id, description):
    if not description.strip():
        print("Error: The task description can't be empty.")
        sys.exit(1)
    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"Error: No task found with ID {task_id}.")
        sys.exit(1)
    task["description"] = description
    task["updatedAt"] = now()
    save_tasks(tasks)
    print(f"Task {task_id} updated successfully")


def delete_task(task_id):
    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"Error: No task found with ID {task_id}.")
        sys.exit(1)
    tasks.remove(task)
    save_tasks(tasks)
    print(f"Task {task_id} deleted successfully")


def mark_task(task_id, status):
    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"Error: No task found with ID {task_id}.")
        sys.exit(1)
    task["status"] = status
    task["updatedAt"] = now()
    save_tasks(tasks)
    print(f"Task {task_id} marked as {status}")


def list_tasks(status=None):
    if status is not None and status not in VALID_STATUSES:
        print(f"Error: Unknown status '{status}'. Use: {', '.join(VALID_STATUSES)}")
        sys.exit(1)
    tasks = load_tasks()
    if status:
        tasks = [t for t in tasks if t["status"] == status]
    if not tasks:
        print("No tasks found.")
        return
    for t in tasks:
        print(f"[{t['id']}] {t['description']}  ({t['status']})  "
              f"created: {t['createdAt']}  updated: {t['updatedAt']}")


# ---------- Reading what the user typed ----------

USAGE = """Usage:
  task-cli add "description"
  task-cli update <id> "new description"
  task-cli delete <id>
  task-cli mark-in-progress <id>
  task-cli mark-done <id>
  task-cli list [todo | in-progress | done]"""
  


def need_args(args, count):
    """Stop with the usage help if the user didn't type enough arguments."""
    if len(args) < count:
        print("Error: Missing arguments.\n")
        print(USAGE)
        sys.exit(1)


def main():
    # sys.argv is everything typed: ["task-cli.py", "add", "Adminstrate the server"]
    # args drops the script name, leaving just the user's input.
    args = sys.argv[1:]
    if not args:
        print(USAGE)
        sys.exit(1)

    command = args[0]

    if command == "add":
        need_args(args, 2)
        add_task(args[1])
    elif command == "update":
        need_args(args, 3)
        update_task(parse_id(args[1]), args[2])
    elif command == "delete":
        need_args(args, 2)
        delete_task(parse_id(args[1]))
    elif command == "mark-in-progress":
        need_args(args, 2)
        mark_task(parse_id(args[1]), "in-progress")
    elif command == "mark-done":
        need_args(args, 2)
        mark_task(parse_id(args[1]), "done")
    elif command == "list":
        list_tasks(args[1] if len(args) > 1 else None)
    else:
        print(f"Error: Unknown command '{command}'.\n")
        print(USAGE)
        sys.exit(1)


# Only run main() when this file is run directly
if __name__ == "__main__":
    main()
