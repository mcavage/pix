#!/usr/bin/env python3
"""Validate every skill under skills/*/SKILL.md."""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end < 0:
        return None
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith("#") or line[0].isspace():
            continue
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip("'\"")
    return fields


def main() -> int:
    errors: list[str] = []
    if not SKILLS.is_dir():
        print("skills/ directory is missing", file=sys.stderr)
        return 1

    entries = sorted(p for p in SKILLS.iterdir() if not p.name.startswith("."))
    if not entries:
        print("skills/ contains no skills", file=sys.stderr)
        return 1

    seen_names: set[str] = set()
    for folder in entries:
        if folder.is_symlink() or not folder.is_dir():
            errors.append(f"{folder.relative_to(ROOT)}: must be a regular directory")
            continue
        if not NAME_RE.fullmatch(folder.name):
            errors.append(f"{folder.relative_to(ROOT)}: invalid skill folder name")
        skill_md = folder / "SKILL.md"
        if not skill_md.is_file() or skill_md.is_symlink():
            errors.append(f"{folder.relative_to(ROOT)}: missing regular SKILL.md")
            continue
        for child in folder.rglob("*"):
            if child.is_symlink():
                errors.append(f"{child.relative_to(ROOT)}: symlinks are not allowed inside a skill")
        front = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if front is None:
            errors.append(f"{skill_md.relative_to(ROOT)}: missing YAML frontmatter")
            continue
        name = front.get("name", "")
        if name != folder.name:
            errors.append(f"{skill_md.relative_to(ROOT)}: frontmatter name {name!r} != folder {folder.name!r}")
        if not front.get("description"):
            errors.append(f"{skill_md.relative_to(ROOT)}: missing frontmatter description")
        if name in seen_names:
            errors.append(f"duplicate skill name: {name}")
        seen_names.add(name)

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"OK: {len(seen_names)} skills validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
