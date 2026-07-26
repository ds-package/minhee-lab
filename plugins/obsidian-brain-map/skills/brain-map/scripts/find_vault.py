#!/usr/bin/env python3
"""Auto-discover Obsidian vaults by locating `.obsidian` config directories
under common locations, and surface common entry-point notes as a hint.

Usage: find_vault.py
Prints a JSON list of {path, entry_notes, approx_note_count} to stdout.
"""
import json
import os

SEARCH_ROOTS = [
    "~",
    "~/Documents",
    "~/Projects",
    "~/Desktop",
    "~/Dropbox",
    "~/OneDrive",
    "~/Library/Mobile Documents/iCloud~md~obsidian/Documents",
]
MAX_DEPTH = 5
SKIP_DIR_NAMES = {
    "node_modules", ".git", ".venv", "venv", "dist", "build", "__pycache__",
    ".cache", ".npm", ".cargo", ".Trash", "Library", "Applications",
    ".rustup", ".next", "Pictures", "Music", "Movies", ".Trash-1000",
}
ENTRY_NOTE_HINTS = [
    "dashboard", "all notes", "index", "home", "moc", "start here",
    "readme", "대시보드", "홈", "인덱스", "시작",
]


def find_vaults():
    seen_roots = set()
    vaults = []

    for raw_root in SEARCH_ROOTS:
        root = os.path.expanduser(raw_root)
        if not os.path.isdir(root) or root in seen_roots:
            continue
        seen_roots.add(root)

        base_depth = root.rstrip(os.sep).count(os.sep)
        for cur_dir, dirs, files in os.walk(root):
            depth = cur_dir.rstrip(os.sep).count(os.sep) - base_depth
            if depth >= MAX_DEPTH:
                dirs[:] = []
                continue

            if ".obsidian" in dirs and os.path.isdir(os.path.join(cur_dir, ".obsidian")):
                if not any(v["path"] == cur_dir for v in vaults):
                    vaults.append(scan_vault(cur_dir))

            dirs[:] = [d for d in dirs if d not in SKIP_DIR_NAMES and not d.startswith(".")]

    return vaults


def scan_vault(vault_path):
    entry_notes = []
    try:
        for f in os.listdir(vault_path):
            name_lower = os.path.splitext(f)[0].lower()
            if any(hint in name_lower for hint in ENTRY_NOTE_HINTS):
                entry_notes.append(f)
    except OSError:
        pass

    note_count = 0
    for cur_dir, dirs, files in os.walk(vault_path):
        dirs[:] = [d for d in dirs if d != ".obsidian" and not d.startswith(".")]
        note_count += sum(1 for f in files if f.endswith(".md"))
        if note_count > 5000:
            break

    return {
        "path": vault_path,
        "entry_notes": sorted(entry_notes),
        "approx_note_count": note_count,
    }


if __name__ == "__main__":
    print(json.dumps(find_vaults(), ensure_ascii=False, indent=2))
