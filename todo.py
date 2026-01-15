#!/usr/bin/env python3
"""
Simple CLI Todo Application with Priority Management
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

# Data file location
DATA_FILE = Path.home() / '.todo_data.json'


def load_tasks():
    """Load tasks from JSON file"""
    if not DATA_FILE.exists():
        return []

    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []


def save_tasks(tasks):
    """Save tasks to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(tasks, f, indent=2)


def add_task(description, priority='medium'):
    """Add a new task with optional priority"""
    tasks = load_tasks()

    # Validate priority
    valid_priorities = ['low', 'medium', 'high']
    if priority not in valid_priorities:
        print(f"Error: Priority must be one of: {', '.join(valid_priorities)}")
        return

    task = {
        'id': len(tasks) + 1,
        'description': description,
        'priority': priority,
        'completed': False,
        'created_at': datetime.now().isoformat()
    }

    tasks.append(task)
    save_tasks(tasks)

    priority_emoji = {'low': '🟢', 'medium': '🟡', 'high': '🔴'}
    print(f"✓ Added task #{task['id']}: {description} {priority_emoji[priority]} [{priority}]")


def list_tasks(filter_priority=None, show_completed=False):
    """List all tasks with optional priority filter"""
    tasks = load_tasks()

    if not tasks:
        print("No tasks found. Add one with: python todo.py add \"Your task\"")
        return

    # Filter by priority if specified
    if filter_priority:
        tasks = [t for t in tasks if t.get('priority') == filter_priority]
        if not tasks:
            print(f"No tasks found with priority: {filter_priority}")
            return

    # Filter by completion status
    if not show_completed:
        tasks = [t for t in tasks if not t.get('completed', False)]

    if not tasks:
        print("No pending tasks! 🎉")
        return

    priority_emoji = {'low': '🟢', 'medium': '🟡', 'high': '🔴'}
    priority_order = {'high': 0, 'medium': 1, 'low': 2}

    # Sort by priority (high to low) then by ID
    tasks.sort(key=lambda t: (priority_order.get(t.get('priority', 'medium'), 1), t['id']))

    header = "Tasks" + (f" (Priority: {filter_priority})" if filter_priority else "")
    print(f"\n{header}:")
    print("-" * 60)

    for task in tasks:
        status = "✓" if task.get('completed') else " "
        priority = task.get('priority', 'medium')
        emoji = priority_emoji.get(priority, '⚪')
        desc = task['description']

        if task.get('completed'):
            print(f"[{status}] #{task['id']}: {desc} (completed)")
        else:
            print(f"[{status}] #{task['id']}: {desc} {emoji} [{priority}]")

    print()


def complete_task(task_id):
    """Mark a task as completed"""
    tasks = load_tasks()

    for task in tasks:
        if task['id'] == task_id:
            task['completed'] = True
            task['completed_at'] = datetime.now().isoformat()
            save_tasks(tasks)
            print(f"✓ Completed task #{task_id}: {task['description']}")
            return

    print(f"Error: Task #{task_id} not found")


def delete_task(task_id):
    """Delete a task"""
    tasks = load_tasks()

    for i, task in enumerate(tasks):
        if task['id'] == task_id:
            removed = tasks.pop(i)
            save_tasks(tasks)
            print(f"✓ Deleted task #{task_id}: {removed['description']}")
            return

    print(f"Error: Task #{task_id} not found")


def show_help():
    """Display help information"""
    help_text = """
Todo CLI - Simple task management with priorities

USAGE:
    python todo.py <command> [arguments]

COMMANDS:
    add <description> [priority]    Add a new task (priority: low, medium, high)
    list [priority]                 List all pending tasks, optionally filter by priority
    list --all                      List all tasks including completed ones
    complete <id>                   Mark a task as completed
    delete <id>                     Delete a task
    help                           Show this help message

EXAMPLES:
    python todo.py add "Buy groceries" high
    python todo.py add "Read a book" low
    python todo.py list
    python todo.py list high
    python todo.py list --all
    python todo.py complete 1
    python todo.py delete 2

PRIORITY LEVELS:
    🔴 high    - Urgent, important tasks
    🟡 medium  - Default priority (if not specified)
    🟢 low     - Nice to have, not urgent
"""
    print(help_text)


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        show_help()
        return

    command = sys.argv[1].lower()

    if command == 'add':
        if len(sys.argv) < 3:
            print("Error: Please provide a task description")
            print("Usage: python todo.py add \"Task description\" [priority]")
            return

        description = sys.argv[2]
        priority = sys.argv[3].lower() if len(sys.argv) > 3 else 'medium'
        add_task(description, priority)

    elif command == 'list':
        if len(sys.argv) > 2:
            arg = sys.argv[2].lower()
            if arg == '--all':
                list_tasks(show_completed=True)
            elif arg in ['low', 'medium', 'high']:
                list_tasks(filter_priority=arg)
            else:
                print(f"Error: Invalid argument '{arg}'")
                print("Use 'list', 'list <priority>', or 'list --all'")
        else:
            list_tasks()

    elif command == 'complete':
        if len(sys.argv) < 3:
            print("Error: Please provide a task ID")
            print("Usage: python todo.py complete <id>")
            return

        try:
            task_id = int(sys.argv[2])
            complete_task(task_id)
        except ValueError:
            print("Error: Task ID must be a number")

    elif command == 'delete':
        if len(sys.argv) < 3:
            print("Error: Please provide a task ID")
            print("Usage: python todo.py delete <id>")
            return

        try:
            task_id = int(sys.argv[2])
            delete_task(task_id)
        except ValueError:
            print("Error: Task ID must be a number")

    elif command in ['help', '--help', '-h']:
        show_help()

    else:
        print(f"Error: Unknown command '{command}'")
        print("Run 'python todo.py help' for usage information")


if __name__ == '__main__':
    main()
