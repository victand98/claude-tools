#!/usr/bin/env python3
"""Check the spec files written by the sdd plugin.

Living specs: spec/<area>/SPEC.md. Change specs (deltas): spec/<area>/changes/*.md.
Only the structural markers are parsed (requirement IDs, Tests:/Verify: lines, Status:, ADDED/MODIFIED/REMOVED
headings), so the prose can be in any language.

Open changes of one area are compared with each other: an ID in two of them is an error in one checkout and a warning
between the worktrees of a repository, where the other change may never be merged.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

LIVING_SPEC = "SPEC.md"
CHANGES_DIR = "changes"
STATUSES = ("proposed", "approved", "implemented")
DELTA_SECTIONS = ("ADDED", "MODIFIED", "REMOVED")

REQUIREMENT = re.compile(r"^\s*[-*]\s+\*\*(?P<id>[A-Z][A-Z0-9]*-\d{3,})\*\*(?P<rest>.*)$")
TRACE = re.compile(r"^\s+(?P<kind>Tests|Verify):\s*(?P<value>.*)$")
REMOVED_MARK = re.compile(r"^\s*Removed\b", re.IGNORECASE)
BACKTICKED = re.compile(r"`([^`]+)`")
TEST_SELECTOR = re.compile(r"(::|#).*$")  # pytest node IDs (file::test) and line anchors (file#L10)
STATUS = re.compile(r"^Status:\s*(?P<value>\S+)", re.IGNORECASE)
TESTS_BASE = re.compile(r"^Tests base:\s*`(?P<value>[^`]+)`", re.IGNORECASE)
HEADING = re.compile(r"^(?P<level>#{1,6})\s+(?P<title>.+?)\s*$")


class Report:
    def __init__(self, root):
        self.root = root
        self.errors = []
        self.warnings = []

    def _where(self, path, line):
        relative = path.relative_to(self.root) if path.is_relative_to(self.root) else path
        return f"{relative}:{line}" if line else f"{relative}"

    def error(self, path, line, message):
        self.errors.append(f"{self._where(path, line)}: error: {message}")

    def warning(self, path, line, message):
        self.warnings.append(f"{self._where(path, line)}: warning: {message}")


def read_lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def parse_living_spec(path):
    """Return {id: {"line", "removed", "trace": [(kind, value, line)]}} and duplicate (id, line) pairs."""
    lines = read_lines(path)
    requirements = {}
    duplicates = []
    tests_base = None
    current = None
    for number, text in enumerate(lines, start=1):
        base = TESTS_BASE.match(text)
        if base:
            tests_base = base.group("value")
        match = REQUIREMENT.match(text)
        if match:
            requirement_id = match.group("id")
            if requirement_id in requirements:
                duplicates.append((requirement_id, number))
                current = None
                continue
            current = {
                "line": number,
                "removed": bool(REMOVED_MARK.match(match.group("rest"))),
                "trace": [],
            }
            requirements[requirement_id] = current
            continue
        trace = TRACE.match(text)
        if trace and current is not None:
            current["trace"].append((trace.group("kind"), trace.group("value").strip(), number))
            continue
        if text.strip() and not text.startswith((" ", "\t")):
            current = None
    return requirements, duplicates, tests_base


def parse_delta(path):
    """Return status (value, line) and {section: [(id, line)]}."""
    status = None
    sections = {name: [] for name in DELTA_SECTIONS}
    section = None
    for number, text in enumerate(read_lines(path), start=1):
        found = STATUS.match(text)
        if found and status is None:
            status = (found.group("value").strip().lower(), number)
        heading = HEADING.match(text)
        if heading:
            words = heading.group("title").split()
            section = words[0].upper() if len(heading.group("level")) == 2 and words else None
            if section not in DELTA_SECTIONS:
                section = None
            continue
        match = REQUIREMENT.match(text)
        if match and section:
            sections[section].append((match.group("id"), number))
    return status, sections


def check_living_spec(path, root, report):
    requirements, duplicates, tests_base = parse_living_spec(path)
    for requirement_id, line in duplicates:
        report.error(path, line, f"{requirement_id} is defined more than once")
    base = root / tests_base if tests_base else root
    for requirement_id, requirement in requirements.items():
        if requirement["removed"]:
            continue
        if not requirement["trace"]:
            report.error(path, requirement["line"], f"{requirement_id} has no Tests: or Verify: line")
            continue
        for kind, value, line in requirement["trace"]:
            if kind != "Tests" or value.lower().startswith("untested"):
                continue
            paths = BACKTICKED.findall(value)
            if not paths:
                report.error(path, line, f"{requirement_id}: Tests: names no `path` (write `untested` if none)")
            for test_path in paths:
                test_path = TEST_SELECTOR.sub("", test_path)
                if not (base / test_path).exists() and not (root / test_path).exists():
                    report.error(path, line, f"{requirement_id}: test path does not exist: {test_path}")
    return requirements


def check_delta(path, living, living_path, strict, report):
    status, sections = parse_delta(path)
    if status is None:
        report.error(path, 0, "missing Status: line")
        return
    value, status_line = status
    if value not in STATUSES:
        report.error(path, status_line, f"Status must be one of {', '.join(STATUSES)}, not {value!r}")
        return

    seen = {}
    for section, entries in sections.items():
        for requirement_id, line in entries:
            if requirement_id in seen:
                report.error(path, line, f"{requirement_id} appears in both {seen[requirement_id]} and {section}")
            seen[requirement_id] = section

    if value == "implemented":
        for section in ("ADDED", "MODIFIED"):
            for requirement_id, line in sections[section]:
                entry = living.get(requirement_id)
                if entry is None or entry["removed"]:
                    report.error(path, line, f"{requirement_id} ({section}) is not folded back into {living_path.name}")
        for requirement_id, line in sections["REMOVED"]:
            entry = living.get(requirement_id)
            if entry is None:
                report.error(path, line, f"{requirement_id} (REMOVED) must stay in {living_path.name} as Removed")
            elif not entry["removed"]:
                report.error(path, line, f"{requirement_id} (REMOVED) is still active in {living_path.name}")
        return

    for requirement_id, line in sections["ADDED"]:
        if requirement_id in living:
            report.error(path, line, f"{requirement_id} (ADDED) already exists in {living_path.name}: IDs are never reused")
    for section in ("MODIFIED", "REMOVED"):
        for requirement_id, line in sections[section]:
            entry = living.get(requirement_id)
            if entry is None or entry["removed"]:
                report.error(path, line, f"{requirement_id} ({section}) is not an active requirement of {living_path.name}")
    message = f"change is {value}, not folded back yet"
    (report.error if strict else report.warning)(path, status_line, message)


def requirement_sections(sections):
    return {requirement_id: section for section, entries in sections.items() for requirement_id, _ in entries}


def check_open_changes(open_changes, root, report):
    """An ID belongs to one open change: two would overwrite each other at fold-back."""
    first = {}
    for path, sections in open_changes:
        for requirement_id in requirement_sections(sections):
            first.setdefault(requirement_id, path)
        for entries in sections.values():
            for requirement_id, line in entries:
                if first[requirement_id] != path:
                    where = first[requirement_id].relative_to(root)
                    report.error(path, line, f"{requirement_id} is also in {where}: one open change per requirement")


def check_other_worktrees(open_changes, other_changes, report):
    for other_path in other_changes:
        others = requirement_sections(parse_delta(other_path)[1])
        clash = False
        for path, sections in open_changes:
            for section, entries in sections.items():
                for requirement_id, line in entries:
                    if requirement_id not in others:
                        continue
                    clash = True
                    if section == others[requirement_id] == "ADDED":
                        message = f"{requirement_id} is also added by {other_path}: take another number"
                    else:
                        message = f"{requirement_id} is also changed by {other_path}: decide which goes first"
                    report.warning(path, line, message)
        if not clash:
            report.warning(open_changes[0][0], 0, f"{other_path} also changes this area, in other requirements")


def git_lines(root, *arguments):
    try:
        return subprocess.run(
            ["git", *arguments], cwd=root, capture_output=True, text=True, check=True
        ).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError):
        return []


def other_worktree_roots(root):
    """The folder that matches root in each other worktree; none outside git."""
    location = git_lines(root, "rev-parse", "--show-toplevel", "--show-prefix")
    if not location:
        return []
    top = Path(location[0]).resolve()
    prefix = location[1] if len(location) > 1 else ""
    listed = git_lines(root, "worktree", "list", "--porcelain")
    paths = [Path(line.removeprefix("worktree ")).resolve() for line in listed if line.startswith("worktree ")]
    return [path / prefix for path in paths if path != top]


def changes_only_in(other_root, root, area):
    """Change specs of an area that another worktree has and this checkout does not."""
    changes = (other_root / area.relative_to(root) / CHANGES_DIR).glob("*.md")
    return sorted(path for path in changes if not (area / CHANGES_DIR / path.name).exists())


def check(root, spec_dir, strict):
    report = Report(root)
    directory = root / spec_dir
    if not directory.is_dir():
        report.error(directory, 0, "spec directory not found")
        return report
    other_roots = other_worktree_roots(root)
    areas = sorted(path for path in directory.iterdir() if path.is_dir())
    for area in areas:
        living_path = area / LIVING_SPEC
        living = check_living_spec(living_path, root, report) if living_path.is_file() else {}
        deltas = sorted((area / CHANGES_DIR).glob("*.md")) if (area / CHANGES_DIR).is_dir() else []
        for delta in deltas:
            check_delta(delta, living, living_path, strict, report)
        parsed = [(delta, *parse_delta(delta)) for delta in deltas]
        open_changes = [(path, sections) for path, status, sections in parsed if status and status[0] != "implemented"]
        if open_changes:
            check_open_changes(open_changes, root, report)
            other_changes = [path for other in other_roots for path in changes_only_in(other, root, area)]
            check_other_worktrees(open_changes, other_changes, report)
    return report


def repository_root():
    try:
        output = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True
        ).stdout.strip()
        return Path(output)
    except (OSError, subprocess.CalledProcessError):
        return Path.cwd()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check living specs and change specs.")
    parser.add_argument("--root", type=Path, help="repository root (default: git top level, else cwd)")
    parser.add_argument("--spec-dir", default="spec", help="spec directory relative to the root (default: spec)")
    parser.add_argument("--strict", action="store_true", help="fail on changes that are not implemented yet")
    arguments = parser.parse_args(argv)

    root = (arguments.root or repository_root()).resolve()
    report = check(root, arguments.spec_dir, arguments.strict)
    for line in report.errors + report.warnings:
        print(line)
    if report.errors:
        print(f"spec check failed: {len(report.errors)} error(s)", file=sys.stderr)
        return 1
    print(f"spec check passed ({len(report.warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
