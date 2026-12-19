#!/usr/bin/env python3
"""Vendor the shared core into each skill's references/ folder.

The canonical core lives in shared/ (CORE.md, timeline.schema.json,
tokens.json). Each skill folder carries generated copies under references/
so copying a single skill folder stays self-contained.

Usage:
    python tools/sync_core.py           # write/refresh vendored copies
    python tools/sync_core.py --check   # fail if any copy is stale/missing

Run --check in CI and before tagging a release.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

CORE_VERSION = "1.0.0"
CORE_FILES = ["CORE.md", "timeline.schema.json", "tokens.json", "versions.md", "qa-template.md"]
# Code vendored from tools/ (step 5): the audio builder, so a copied skill
# folder can run the audio step without the repo.
CODE_FILES = ["audio_builder.py"]
CODE_HEADER = (
    "# GENERATED from tools/audio_builder.py (core_version: "
    + CORE_VERSION
    + ") by tools/sync_core.py.\n"
    "# Do not edit this copy. Edit tools/audio_builder.py and re-run "
    "the sync.\n\n"
)
GENERATED_HEADER = (
    "<!-- GENERATED from shared/CORE.md (core_version: "
    + CORE_VERSION
    + ") by tools/sync_core.py.\n"
    "     Do not edit this copy. Edit shared/CORE.md and re-run the sync. -->\n\n"
)


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def skill_dirs(root: Path) -> list[Path]:
    return sorted(
        p.parent
        for p in root.glob("*/SKILL.md")
        if p.parent.name not in {"shared", "tools"}
    )


def expected_content(root: Path, name: str) -> str:
    text = (root / "shared" / name).read_text(encoding="utf-8")
    if name == "CORE.md":
        return GENERATED_HEADER + text
    return text


def expected_code_content(root: Path, name: str) -> str:
    text = (root / "tools" / name).read_text(encoding="utf-8")
    if text.startswith("#!"):
        shebang, _, rest = text.partition("\n")
        return shebang + "\n" + CODE_HEADER + rest
    return CODE_HEADER + text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify vendored copies match shared/ without writing",
    )
    args = parser.parse_args()

    root = repo_root()
    skills = skill_dirs(root)
    if not skills:
        print("no skill folders found", file=sys.stderr)
        return 1

    problems: list[str] = []
    for skill in skills:
        for name in CORE_FILES + CODE_FILES:
            target = skill / "references" / name
            expected = (expected_content(root, name) if name in CORE_FILES
                        else expected_code_content(root, name))
            if args.check:
                if not target.exists():
                    problems.append(f"missing: {target.relative_to(root)}")
                elif target.read_text(encoding="utf-8") != expected:
                    problems.append(f"stale: {target.relative_to(root)}")
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                if not target.exists() or target.read_text(encoding="utf-8") != expected:
                    target.write_text(expected, encoding="utf-8")
                    print(f"synced {target.relative_to(root)}")

    if args.check:
        if problems:
            print("vendored core copies are out of sync:", file=sys.stderr)
            for problem in problems:
                print(f"  {problem}", file=sys.stderr)
            print("run: python tools/sync_core.py", file=sys.stderr)
            return 1
        print(
            f"ok: {len(skills)} skills x {len(CORE_FILES) + len(CODE_FILES)} core files "
            f"in sync (core_version {CORE_VERSION})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
