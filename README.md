# Todo CLI

A simple, elegant command-line todo application with priority management.

## Features

### Core Functionality
- ✅ Add tasks with descriptions
- ✅ List all pending tasks
- ✅ Mark tasks as completed
- ✅ Delete tasks
- ✅ Persistent storage (JSON-based)

### Enhanced Features (Implemented)
- 🎯 **Priority Levels**: Assign priorities to tasks (high, medium, low)
- 🔍 **Priority Filtering**: Filter tasks by priority level
- 📊 **Smart Sorting**: Tasks automatically sorted by priority (high → medium → low)
- 🎨 **Visual Indicators**: Color-coded emojis for quick priority identification
  - 🔴 High priority - Urgent, important tasks
  - 🟡 Medium priority - Default priority level
  - 🟢 Low priority - Nice to have, not urgent

## Installation

No external dependencies required! Just Python 3.6+

```bash
# Clone the repository
git clone <repository-url>
cd claude

# Make the script executable (optional)
chmod +x todo.py
```

## Usage

### Add a Task

```bash
# Add a task with default (medium) priority
python todo.py add "Buy groceries"

# Add a task with specific priority
python todo.py add "Fix critical bug" high
python todo.py add "Read documentation" low
```

### List Tasks

```bash
# List all pending tasks (sorted by priority)
python todo.py list

# Filter tasks by priority
python todo.py list high
python todo.py list medium
python todo.py list low

# Show all tasks including completed ones
python todo.py list --all
```

### Complete a Task

```bash
# Mark task #1 as completed
python todo.py complete 1
```

### Delete a Task

```bash
# Delete task #2
python todo.py delete 2
```

### Get Help

```bash
python todo.py help
```

## Examples

```bash
$ python todo.py add "Deploy to production" high
✓ Added task #1: Deploy to production 🔴 [high]

$ python todo.py add "Update README" medium
✓ Added task #2: Update README 🟡 [medium]

$ python todo.py add "Refactor old code" low
✓ Added task #3: Refactor old code 🟢 [low]

$ python todo.py list

Tasks:
------------------------------------------------------------
[ ] #1: Deploy to production 🔴 [high]
[ ] #2: Update README 🟡 [medium]
[ ] #3: Refactor old code 🟢 [low]

$ python todo.py list high

Tasks (Priority: high):
------------------------------------------------------------
[ ] #1: Deploy to production 🔴 [high]

$ python todo.py complete 1
✓ Completed task #1: Deploy to production
```

## Data Storage

Tasks are stored in `~/.todo_data.json` in your home directory. The file is created automatically when you add your first task.

## Running the Tests

The tests use [pytest](https://docs.pytest.org/). The app itself still has no dependencies; pytest is only needed to run the tests.

```bash
# Install pytest (once)
python -m pip install -r requirements-dev.txt

# Run all tests
python -m pytest

# Show each test name as it runs
python -m pytest -v

# Run only the tests whose name contains a word, e.g. "delete"
python -m pytest -k delete
```

The tests live in `test_todo.py`. Each test uses its own temporary data file, so running them never reads or changes your real `~/.todo_data.json`.

One test is marked `xfail` (expected to fail): it documents a known bug where a task added after a delete can reuse an existing ID. Once that bug is fixed, remove the `xfail` marker.

## Implementation Details

### Feature: Priority Management

The priority management system was implemented as an enhancement to the basic todo functionality:

1. **Priority Assignment**: Each task can be assigned a priority level (high, medium, low) when created
2. **Automatic Sorting**: Tasks are automatically sorted by priority order for better visibility
3. **Visual Feedback**: Color-coded emojis provide instant visual feedback about task urgency
4. **Filtering Capability**: Users can filter their task list to focus on specific priority levels

This enhancement addresses the common need to distinguish between urgent and non-urgent tasks, making the todo application much more practical for real-world use.

## Requirements

- Python 3.6 or higher
- No external dependencies (uses only standard library)

## License

MIT License - Feel free to use and modify as needed.
