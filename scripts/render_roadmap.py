#!/usr/bin/env python3
"""Sync roadmap node markers (checkbox + status) from concept frontmatter (design spec §5.5, §9).

Usage: render_roadmap.py <subject> [--check]

Node lines look like:  - [ ] [[id]] · depth · status[ · anything else]
Only the checkbox and the status field are rewritten; every other byte is kept.
--check writes nothing and exits 1 if any marker is out of date.
Canvas generation is not part of Phase 1.
"""
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass, field
from pathlib import Path

from cairn_common import FrontmatterError, read_note, subjects_dir

DONE_STATUSES = {"known", "tested-out"}

NODE_RE = re.compile(
    r"^(?P<lead>\s*- \[)(?P<box>[ xX])(?P<mid>\] \[\[(?P<id>[^\]|#]+)(?:[|#][^\]]*)?\]\] · "
    r"(?P<depth>[^·]+?) · )(?P<status>[a-z-]+)(?P<rest>.*)$"
)


@dataclass
class SyncResult:
    text: str
    changes: list[tuple[str, str, str]] = field(default_factory=list)  # (id, old, new)
    errors: list[str] = field(default_factory=list)


def concept_status(concepts: Path, node_id: str) -> str | None:
    path = concepts / f"{node_id}.md"
    if not path.is_file():
        return None
    try:
        fm, _ = read_note(path)
    except FrontmatterError:
        return None
    status = fm.get("status")
    return status if isinstance(status, str) else None


def sync_markers(subject_path: Path) -> SyncResult:
    """Compute the roadmap text with up-to-date markers. Does not write anything."""
    roadmap = subject_path / "roadmap.md"
    with roadmap.open(encoding="utf-8", newline="") as f:
        text = f.read()
    concepts = subject_path / "concepts"
    result = SyncResult(text="")
    out = []
    for line in text.splitlines(keepends=True):
        content = line.rstrip("\r\n")
        ending = line[len(content):]
        m = NODE_RE.match(content)
        if not m:
            out.append(line)
            continue
        node_id = m["id"].strip()
        status = concept_status(concepts, node_id)
        if status is None:
            result.errors.append(f"unknown node {node_id} (no readable concept note with a status)")
            out.append(line)
            continue
        box = "x" if status in DONE_STATUSES else " "
        new = f"{m['lead']}{box}{m['mid']}{status}{m['rest']}"
        if new != content:
            result.changes.append((node_id, f"[{m['box']}] {m['status']}", f"[{box}] {status}"))
        out.append(new + ending)
    result.text = "".join(out)
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("subject")
    ap.add_argument("--check", action="store_true", help="report stale markers; write nothing")
    args = ap.parse_args()

    subject_path = subjects_dir() / args.subject
    roadmap = subject_path / "roadmap.md"
    if not roadmap.is_file():
        print(f"ERROR {roadmap}: no roadmap")
        return 1

    result = sync_markers(subject_path)
    for err in result.errors:
        print(f"ERROR {err}")
    if args.check:
        for node_id, old, new in result.changes:
            print(f"STALE {node_id}: {old} → {new}")
        failed = bool(result.changes or result.errors)
    else:
        if result.changes:
            with roadmap.open("w", encoding="utf-8", newline="") as f:
                f.write(result.text)
        for node_id, old, new in result.changes:
            print(f"updated {node_id}: {old} → {new}")
        failed = bool(result.errors)
    if not failed:
        print("OK")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
