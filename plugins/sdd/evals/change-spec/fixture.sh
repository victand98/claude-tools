#!/usr/bin/env bash
# A small to-do app with one area and its living spec, committed on main.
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
