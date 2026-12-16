#!/usr/bin/env python3
"""Cairn Learn state changes: every write a skill makes, validated (design spec §21.5).

Usage: cairn.py <command> [args]   (cairn.py <command> -h for details)

Data folder: init, migrate
Each command prints one line saying what it wrote, or ERROR and exits 1.
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from cairn_common import CODE_ROOT, DEFAULT_HOME, FrontmatterError, data_home, fail, parse_date, today


class CairnError(ValueError):
    pass


# ---------- data folder ----------

def init() -> Path:
    home = data_home()
    (home / "vault" / "subjects").mkdir(parents=True, exist_ok=True)
    (home / "code").mkdir(exist_ok=True)
    for name in ("vault", "code"):
        target = home / name / ".gitignore"
        if not target.exists():
            shutil.copy(CODE_ROOT / "templates" / f"{name}.gitignore", target)
    return home


def migrate(dest: Path) -> list[str]:
    """Copy vault/, code/ and config.yaml from the repo into a data folder. The originals stay."""
    dest = dest.expanduser().resolve()
    if dest == CODE_ROOT or CODE_ROOT in dest.parents:
        raise CairnError(f"{dest} is inside the repo; pick a folder outside it")
    if not (CODE_ROOT / "vault").is_dir():
        raise CairnError(f"nothing to migrate: no vault/ in {CODE_ROOT}")
    if dest.exists() and any(dest.iterdir()):
        raise CairnError(f"{dest} is not empty; refusing to mix data folders")
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in ("vault", "code", "config.yaml"):
        src = CODE_ROOT / name
        if src.is_dir():
            shutil.copytree(src, dest / name, symlinks=True)
        elif src.is_file():
            shutil.copy2(src, dest / name)
        else:
            continue
        copied.append(name)
    return copied


# ---------- CLI ----------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name, help_, *, subject=True, concept=False, date=True):
        p = sub.add_parser(name, help=help_)
        if subject:
            p.add_argument("subject")
        if concept:
            p.add_argument("concept", help="concept id, e.g. rust-ownership")
        if date:
            p.add_argument("--date", type=parse_date, help="default: today")
        return p

    cmd("init", "create the data folder", subject=False, date=False)
    p = cmd("migrate", "copy vault/, code/, config.yaml out of the repo", subject=False, date=False)
    p.add_argument("--to", type=Path, default=DEFAULT_HOME, help=f"default: {DEFAULT_HOME}")

    a = ap.parse_args(argv)
    day = getattr(a, "date", None) or today()
    try:
        if a.cmd == "init":
            out = f"data folder: {init()}"
        elif a.cmd == "migrate":
            copied = migrate(a.to)
            out = f"copied {', '.join(copied)} to {a.to}; the originals in {CODE_ROOT} are untouched"
            if a.to.expanduser().resolve() != DEFAULT_HOME:
                out += f"\nset CAIRN_HOME={a.to.expanduser().resolve()} so the scripts use it"
    except (CairnError, FrontmatterError, ValueError, KeyError) as e:
        fail(str(e))
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
