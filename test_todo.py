"""
Tests for todo.py

Run them with:
    python -m pytest

Each test gets its own temporary data file (see the `data_file` fixture),
so your real ~/.todo_data.json is never read or modified.
"""

import json
import sys

import pytest

import todo


# ---------------------------------------------------------------------------
# Fixtures (shared setup that pytest runs before each test that asks for it)
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def data_file(tmp_path, monkeypatch):
    """Point todo.DATA_FILE at a fresh temporary file for every test.

    `tmp_path` is a temporary folder pytest creates (and cleans up) for us.
    `monkeypatch` lets us replace todo.DATA_FILE only while the test runs.
    `autouse=True` means every test uses this automatically, so no test can
    ever touch the real data file by accident.
    """
    path = tmp_path / "todo_data.json"
    monkeypatch.setattr(todo, "DATA_FILE", path)
    return path


def run_cli(monkeypatch, *args):
    """Run todo.main() as if typed on the command line: python todo.py <args>."""
    monkeypatch.setattr(sys, "argv", ["todo.py", *args])
    todo.main()


# ---------------------------------------------------------------------------
# Storage
# ---------------------------------------------------------------------------

def test_load_tasks_returns_empty_list_when_file_missing(data_file):
    assert not data_file.exists()
    assert todo.load_tasks() == []


def test_load_tasks_returns_empty_list_when_file_is_corrupted(data_file):
    data_file.write_text("this is not json")
    assert todo.load_tasks() == []


def test_save_then_load_round_trip(data_file):
    tasks = [{"id": 1, "description": "Test", "priority": "low", "completed": False}]
    todo.save_tasks(tasks)
    assert json.loads(data_file.read_text()) == tasks
    assert todo.load_tasks() == tasks


# ---------------------------------------------------------------------------
# Adding tasks
# ---------------------------------------------------------------------------

def test_add_task_saves_task_with_default_medium_priority(capsys):
    todo.add_task("Buy groceries")

    tasks = todo.load_tasks()
    assert len(tasks) == 1
    task = tasks[0]
    assert task["id"] == 1
    assert task["description"] == "Buy groceries"
    assert task["priority"] == "medium"
    assert task["completed"] is False
    assert "created_at" in task

    # capsys captures what the function printed
    assert "Added task #1: Buy groceries" in capsys.readouterr().out


@pytest.mark.parametrize("priority", ["low", "medium", "high"])
def test_add_task_accepts_each_valid_priority(priority):
    todo.add_task("Something", priority)
    assert todo.load_tasks()[0]["priority"] == priority


def test_add_task_rejects_invalid_priority(capsys):
    todo.add_task("Something", "urgent")

    assert todo.load_tasks() == []
    assert "Error: Priority must be one of" in capsys.readouterr().out


def test_add_task_gives_increasing_ids():
    todo.add_task("First")
    todo.add_task("Second")
    todo.add_task("Third")
    assert [t["id"] for t in todo.load_tasks()] == [1, 2, 3]


# ---------------------------------------------------------------------------
# Listing tasks
# ---------------------------------------------------------------------------

def test_list_tasks_when_empty(capsys):
    todo.list_tasks()
    assert "No tasks found" in capsys.readouterr().out


def test_list_tasks_sorts_by_priority_high_first(capsys):
    todo.add_task("Low task", "low")
    todo.add_task("High task", "high")
    todo.add_task("Medium task", "medium")
    capsys.readouterr()  # throw away the "Added task" messages

    todo.list_tasks()
    out = capsys.readouterr().out

    assert out.index("High task") < out.index("Medium task") < out.index("Low task")


def test_list_tasks_filters_by_priority(capsys):
    todo.add_task("High task", "high")
    todo.add_task("Low task", "low")
    capsys.readouterr()

    todo.list_tasks(filter_priority="high")
    out = capsys.readouterr().out

    assert "Priority: high" in out
    assert "High task" in out
    assert "Low task" not in out


def test_list_tasks_filter_with_no_match(capsys):
    todo.add_task("Low task", "low")
    capsys.readouterr()

    todo.list_tasks(filter_priority="high")
    assert "No tasks found with priority: high" in capsys.readouterr().out


def test_list_tasks_hides_completed_by_default(capsys):
    todo.add_task("Done task")
    todo.add_task("Open task")
    todo.complete_task(1)
    capsys.readouterr()

    todo.list_tasks()
    out = capsys.readouterr().out

    assert "Open task" in out
    assert "Done task" not in out


def test_list_tasks_show_completed_includes_them(capsys):
    todo.add_task("Done task")
    todo.complete_task(1)
    capsys.readouterr()

    todo.list_tasks(show_completed=True)
    out = capsys.readouterr().out

    assert "[✓] #1: Done task (completed)" in out


def test_list_tasks_all_completed_message(capsys):
    todo.add_task("Only task")
    todo.complete_task(1)
    capsys.readouterr()

    todo.list_tasks()
    assert "No pending tasks!" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Completing tasks
# ---------------------------------------------------------------------------

def test_complete_task_marks_it_done(capsys):
    todo.add_task("Write tests")
    todo.complete_task(1)

    task = todo.load_tasks()[0]
    assert task["completed"] is True
    assert "completed_at" in task
    assert "Completed task #1: Write tests" in capsys.readouterr().out


def test_complete_task_unknown_id(capsys):
    todo.add_task("Write tests")
    todo.complete_task(99)

    assert todo.load_tasks()[0]["completed"] is False
    assert "Error: Task #99 not found" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Deleting tasks
# ---------------------------------------------------------------------------

def test_delete_task_removes_it(capsys):
    todo.add_task("Keep me")
    todo.add_task("Delete me")
    todo.delete_task(2)

    tasks = todo.load_tasks()
    assert [t["description"] for t in tasks] == ["Keep me"]
    assert "Deleted task #2: Delete me" in capsys.readouterr().out


def test_delete_task_unknown_id(capsys):
    todo.add_task("Keep me")
    todo.delete_task(42)

    assert len(todo.load_tasks()) == 1
    assert "Error: Task #42 not found" in capsys.readouterr().out


@pytest.mark.xfail(
    reason="Known bug: new IDs are len(tasks) + 1, so after a delete "
    "a new task can reuse an ID that still exists.",
    strict=True,
)
def test_ids_stay_unique_after_delete():
    todo.add_task("A")
    todo.add_task("B")
    todo.add_task("C")
    todo.delete_task(1)
    todo.add_task("D")  # currently gets id 3, same as "C"

    ids = [t["id"] for t in todo.load_tasks()]
    assert len(ids) == len(set(ids))


# ---------------------------------------------------------------------------
# Command line (main)
# ---------------------------------------------------------------------------

def test_cli_add_with_priority(monkeypatch):
    run_cli(monkeypatch, "add", "Fix bug", "HIGH")
    task = todo.load_tasks()[0]
    assert task["description"] == "Fix bug"
    assert task["priority"] == "high"  # the CLI lowercases the priority


def test_cli_add_without_description(monkeypatch, capsys):
    run_cli(monkeypatch, "add")
    assert "Please provide a task description" in capsys.readouterr().out
    assert todo.load_tasks() == []


def test_cli_list_priority_filter(monkeypatch, capsys):
    run_cli(monkeypatch, "add", "High task", "high")
    run_cli(monkeypatch, "add", "Low task", "low")
    capsys.readouterr()

    run_cli(monkeypatch, "list", "low")
    out = capsys.readouterr().out
    assert "Low task" in out
    assert "High task" not in out


def test_cli_list_all(monkeypatch, capsys):
    run_cli(monkeypatch, "add", "Done task")
    run_cli(monkeypatch, "complete", "1")
    capsys.readouterr()

    run_cli(monkeypatch, "list", "--all")
    assert "Done task (completed)" in capsys.readouterr().out


def test_cli_list_invalid_argument(monkeypatch, capsys):
    run_cli(monkeypatch, "list", "banana")
    assert "Error: Invalid argument 'banana'" in capsys.readouterr().out


def test_cli_complete_and_delete(monkeypatch):
    run_cli(monkeypatch, "add", "One")
    run_cli(monkeypatch, "add", "Two")
    run_cli(monkeypatch, "complete", "1")
    run_cli(monkeypatch, "delete", "2")

    tasks = todo.load_tasks()
    assert len(tasks) == 1
    assert tasks[0]["completed"] is True


@pytest.mark.parametrize("command", ["complete", "delete"])
def test_cli_rejects_non_numeric_id(monkeypatch, capsys, command):
    run_cli(monkeypatch, command, "abc")
    assert "Task ID must be a number" in capsys.readouterr().out


def test_cli_unknown_command(monkeypatch, capsys):
    run_cli(monkeypatch, "fly")
    assert "Unknown command 'fly'" in capsys.readouterr().out


def test_cli_no_arguments_shows_help(monkeypatch, capsys):
    run_cli(monkeypatch)
    assert "USAGE:" in capsys.readouterr().out
