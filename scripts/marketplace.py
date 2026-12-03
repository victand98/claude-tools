#!/usr/bin/env python3
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
PLUGINS_DIR = "plugins"
TEMPLATE_DIR = "templates/plugin"
MARKETPLACE_FILE = ".claude-plugin/marketplace.json"
PLUGIN_MANIFEST_FILE = ".claude-plugin/plugin.json"
RELEASE_CONFIG_FILE = "release-please-config.json"
RELEASE_MANIFEST_FILE = ".release-please-manifest.json"
UNRELEASED_VERSION = "0.0.0"
NAME_PATTERN = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def source_of(name):
    return f"./{PLUGINS_DIR}/{name}"


def package_of(name):
    return f"{PLUGINS_DIR}/{name}"


def create_plugin(root, name, description):
    if not NAME_PATTERN.fullmatch(name):
        raise SystemExit(f"Plugin name must be kebab-case: {name!r}")
    target = root / PLUGINS_DIR / name
    if target.exists():
        raise SystemExit(f"Plugin already exists: {target}")

    shutil.copytree(root / TEMPLATE_DIR, target)
    for document in target.rglob("*.md"):
        text = document.read_text(encoding="utf-8")
        text = text.replace("__NAME__", name).replace("__DESCRIPTION__", description)
        document.write_text(text, encoding="utf-8")

    manifest_path = target / PLUGIN_MANIFEST_FILE
    write_json(manifest_path, {**read_json(manifest_path), "name": name, "description": description})

    marketplace = read_json(root / MARKETPLACE_FILE)
    marketplace["plugins"].append({"name": name, "source": source_of(name), "description": description})
    marketplace["plugins"].sort(key=lambda entry: entry["name"])
    write_json(root / MARKETPLACE_FILE, marketplace)

    config = read_json(root / RELEASE_CONFIG_FILE)
    config["packages"][package_of(name)] = {
        "component": name,
        "extra-files": [{"type": "json", "path": PLUGIN_MANIFEST_FILE, "jsonpath": "$.version"}],
    }
    write_json(root / RELEASE_CONFIG_FILE, config)

    versions = read_json(root / RELEASE_MANIFEST_FILE)
    versions[package_of(name)] = UNRELEASED_VERSION
    write_json(root / RELEASE_MANIFEST_FILE, versions)


def find_inconsistencies(root):
    entries = {entry["name"]: entry for entry in read_json(root / MARKETPLACE_FILE)["plugins"]}
    packages = read_json(root / RELEASE_CONFIG_FILE)["packages"]
    versions = read_json(root / RELEASE_MANIFEST_FILE)
    names = sorted(path.name for path in (root / PLUGINS_DIR).iterdir() if path.is_dir())
    problems = []

    for name in names:
        directory = root / PLUGINS_DIR / name
        if not (directory / PLUGIN_MANIFEST_FILE).is_file():
            problems.append(f"{name}: missing {PLUGIN_MANIFEST_FILE}")
            continue
        manifest = read_json(directory / PLUGIN_MANIFEST_FILE)
        entry = entries.get(name)
        if manifest.get("name") != name:
            problems.append(f"{name}: plugin.json name does not match its directory")
        if not (directory / "README.md").is_file():
            problems.append(f"{name}: missing README.md")
        if entry is None or entry.get("source") != source_of(name):
            problems.append(f"{name}: not registered in {MARKETPLACE_FILE} with source {source_of(name)}")
        elif "version" in entry:
            problems.append(f"{name}: declare version only in plugin.json")
        if package_of(name) not in packages:
            problems.append(f"{name}: missing from {RELEASE_CONFIG_FILE}")
        if manifest.get("version") is None or manifest.get("version") != versions.get(package_of(name)):
            problems.append(f"{name}: plugin.json version differs from {RELEASE_MANIFEST_FILE}")

    registered = (
        [(name, MARKETPLACE_FILE) for name in entries]
        + [(Path(package).name, RELEASE_CONFIG_FILE) for package in packages]
        + [(Path(package).name, RELEASE_MANIFEST_FILE) for package in versions]
    )
    problems += [f"{name}: listed in {file} but has no directory" for name, file in registered if name not in names]
    return problems


def validate_with_claude(root):
    has_plugins = bool(read_json(root / MARKETPLACE_FILE)["plugins"])
    # --strict rejects a marketplace that has no plugins yet.
    commands = [[str(root), *(["--strict"] if has_plugins else [])]]
    commands += [[str(path), "--strict"] for path in sorted((root / PLUGINS_DIR).iterdir()) if path.is_dir()]
    for arguments in commands:
        subprocess.run(["claude", "plugin", "validate", *arguments], check=True)


def check(root):
    problems = find_inconsistencies(root)
    if problems:
        raise SystemExit("\n".join(problems))
    validate_with_claude(root)


def main():
    parser = argparse.ArgumentParser(description="Manage the plugins of this marketplace.")
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="scaffold and register a plugin")
    new.add_argument("name")
    new.add_argument("description")
    commands.add_parser("check", help="verify registration and validate manifests")
    arguments = parser.parse_args()

    if arguments.command == "new":
        create_plugin(REPOSITORY_ROOT, arguments.name, arguments.description)
    else:
        check(REPOSITORY_ROOT)


if __name__ == "__main__":
    sys.exit(main())
