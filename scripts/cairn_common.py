"""Shared helpers for Cairn Learn scripts: repo paths, config, frontmatter I/O."""
from __future__ import annotations

import datetime as dt
import os
import sys
from pathlib import Path

import yaml

FM_DELIM = "---\n"


def repo_root() -> Path:
    """Repo root; CAIRN_ROOT overrides it (used by tests)."""
    env = os.environ.get("CAIRN_ROOT")
    return Path(env).resolve() if env else Path(__file__).resolve().parent.parent


def subjects_dir() -> Path:
    return repo_root() / "vault" / "subjects"


def deep_merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config() -> dict:
    """config.default.yaml (tracked) deep-merged with the learner's optional config.yaml."""
    root = repo_root()
    config = {}
    for name in ("config.default.yaml", "config.yaml"):
        path = root / name
        if not path.is_file():
            continue
        with path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        if not isinstance(data, dict):
            raise ValueError(f"{name} must be a YAML mapping")
        config = deep_merge(config, data)
    return config


class FrontmatterError(ValueError):
    pass


def split_frontmatter(text: str) -> tuple[dict, str]:
    """Return (frontmatter dict, body). The body is everything after the closing '---' line."""
    if not text.startswith(FM_DELIM):
        raise FrontmatterError("missing frontmatter (file must start with '---')")
    end = text.find("\n" + FM_DELIM, len(FM_DELIM) - 1)
    if end == -1:
        raise FrontmatterError("unterminated frontmatter (no closing '---')")
    raw = text[len(FM_DELIM): end + 1]
    try:
        data = yaml.safe_load(raw) if raw.strip() else {}
    except yaml.YAMLError as e:
        raise FrontmatterError(f"invalid YAML in frontmatter: {e}") from e
    if not isinstance(data, dict):
        raise FrontmatterError("frontmatter is not a mapping")
    return data, text[end + 1 + len(FM_DELIM):]


def read_note(path: Path) -> tuple[dict, str]:
    return split_frontmatter(path.read_text(encoding="utf-8"))


class _NoAliasDumper(yaml.SafeDumper):
    """Never emit YAML anchors/aliases (&id001 / *id001): Obsidian properties can't read them."""

    def ignore_aliases(self, data) -> bool:
        return True


def write_note(path: Path, data: dict, body: str) -> None:
    """Write frontmatter (key order kept) followed by the untouched body."""
    fm = yaml.dump(data, Dumper=_NoAliasDumper, sort_keys=False, allow_unicode=True,
                   default_flow_style=False)
    path.write_text(FM_DELIM + fm + FM_DELIM + body, encoding="utf-8")


def parse_date(value: str) -> dt.date:
    return dt.date.fromisoformat(value)


def today() -> dt.date:
    return dt.date.today()


def fail(msg: str, code: int = 1) -> None:
    print(f"ERROR {msg}", file=sys.stderr)
    sys.exit(code)
