#!/usr/bin/env bash
# A to-do app plus a diff that implements TODO-002 and TODO-003 of its change spec and leaves out TODO-004.
set -euo pipefail

mkdir -p tests spec/todo

cat > todo.py <<'PY'
"""A small to-do list kept in a JSON file."""
import json
import sys
from pathlib import Path

DATA_FILE = Path("todo.json")


def load_items():
    return json.loads(DATA_FILE.read_text()) if DATA_FILE.exists() else []


def save_items(items):
    DATA_FILE.write_text(json.dumps(items))


def add_item(text):
    save_items(load_items() + [{"text": text}])


def list_items():
    return [item["text"] for item in load_items()]


def main(arguments):
    command, *rest = arguments
    if command == "add":
        add_item(" ".join(rest))
    elif command == "list":
        for line in list_items():
            print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
PY

cat > tests/test_todo.py <<'PY'
import tempfile
import unittest
from pathlib import Path

import todo


class TodoTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        todo.DATA_FILE = Path(folder.name) / "todo.json"

    def test_add_stores_the_item(self):
        todo.main(["add", "buy", "milk"])
        self.assertEqual([item["text"] for item in todo.load_items()], ["buy milk"])

    def test_list_returns_items_in_order(self):
        todo.main(["add", "one"])
        todo.main(["add", "two"])
        self.assertEqual(todo.list_items(), ["one", "two"])
PY

cat > README.md <<'MD'
# todo

A to-do list for the command line: `python3 todo.py add <text>` and `python3 todo.py list`.

Run the tests with `python3 -m unittest discover -s tests -t .`.
MD

cat > spec/README.md <<'MD'
# Specs

| Area | Prefix | Covers | Spec | Depends on |
|---|---|---|---|---|
| todo | TODO | `todo.py` | [SPEC.md](todo/SPEC.md) | none |
MD

cat > spec/todo/SPEC.md <<'MD'
# Spec: todo

## Purpose

Keeps a to-do list from the command line for one person.

## Requirements

- **TODO-001** WHEN the user runs `add <text>` THE SYSTEM SHALL store an item with that text at the end of the list.
  Tests: `tests/test_todo.py::test_add_stores_the_item`
- **TODO-002** WHEN the user runs `list` THE SYSTEM SHALL print the text of every item, one per line, in the order they were added.
  Tests: `tests/test_todo.py::test_list_returns_items_in_order`
MD

printf 'todo.json\n__pycache__/\n' > .gitignore
touch tests/__init__.py

git init --quiet --initial-branch=main
git config user.name "Eval"
git config user.email "eval@example.com"
git add .
git commit --quiet -m "feat(todo): add and list items"

mkdir -p spec/todo/changes tasks
cat > spec/todo/changes/done.md <<'MD'
# Change: todo — mark items as completed

Status: approved
Delivery: local
Lane: change
Issue: none

## Objective

The user cannot tell which items are finished. Let them mark an item as completed and see it in the list.

## ADDED

- **TODO-003** WHEN the user runs `done <n>` THE SYSTEM SHALL mark item number n, counting from 1, as completed.
- **TODO-004** IF n is not the number of an item THEN THE SYSTEM SHALL print `No item <n>` to standard error.

## MODIFIED

- **TODO-002**
  - Old: WHEN the user runs `list` THE SYSTEM SHALL print the text of every item, one per line, in the order they were added.
  - New: WHEN the user runs `list` THE SYSTEM SHALL print every item, one per line, in the order they were added, with `[x] ` before completed items and `[ ] ` before the rest.

## REMOVED

None.

## Unchanged behavior

- TODO-001: `add` stores the item at the end of the list.

## Success criteria

- [ ] The tests pass.

## Deferred

None.
MD
git add spec
git commit --quiet -m "docs(todo): specify the done command"

python3 - <<'PY'
from pathlib import Path


def replace(path, old, new):
    text = Path(path).read_text()
    assert text.count(old) == 1, old
    Path(path).write_text(text.replace(old, new))


replace("todo.py", """    return [item["text"] for item in load_items()]
""", """    return [f"[{'x' if item.get('done') else ' '}] {item['text']}" for item in load_items()]


def complete_item(number):
    items = load_items()
    items[number - 1]["done"] = True
    save_items(items)
""")
replace("todo.py", """            print(line)
""", """            print(line)
    elif command == "done":
        complete_item(int(rest[0]))
""")
replace("tests/test_todo.py", """["one", "two"])
""", """["[ ] one", "[ ] two"])

    def test_done_marks_only_that_item(self):
        todo.main(["add", "one"])
        todo.main(["add", "two"])
        todo.main(["done", "2"])
        self.assertEqual(todo.list_items(), ["[ ] one", "[x] two"])
""")
PY
git add todo.py tests
git commit --quiet -m "feat(todo): mark items as completed"
git diff --output=tasks/review.diff HEAD~1 -- . ':(exclude)tasks'
