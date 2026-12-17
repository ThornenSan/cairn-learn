"""Shared helpers for Cairn Learn scripts: repo paths, config, frontmatter I/O."""
from __future__ import annotations

import datetime as dt
import os
import sys
from pathlib import Path

import yaml

FM_DELIM = "---\n"


CODE_ROOT = Path(__file__).resolve().parent.parent  # the system: scripts, skills, templates
DEFAULT_HOME = Path.home() / "CairnLearn"


def data_home() -> Path:
    """The learner's data folder (vault/, code/, config.yaml; spec §21.4).

    CAIRN_HOME if set; else ~/CairnLearn once it exists; else the repo itself while it still
    holds a vault/ from before the move (`cairn.py migrate`).
    """
    env = os.environ.get("CAIRN_HOME")
    if env:
        return Path(env).expanduser().resolve()
    if DEFAULT_HOME.is_dir() or not (CODE_ROOT / "vault").is_dir():
        return DEFAULT_HOME
    return CODE_ROOT


def subjects_dir() -> Path:
    return data_home() / "vault" / "subjects"


def safe_name(name: str, kind: str = "name") -> str:
    """One plain file or folder name, so tool input never reaches outside the data folder."""
    if not name or name.startswith(".") or any(c in name for c in "/\\\0"):
        raise ValueError(f"bad {kind} {name!r}: one name, without slashes or a leading dot")
    return name


def deep_merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config() -> dict:
    """config.default.yaml (system) deep-merged with the learner's optional config.yaml (data)."""
    config = {}
    for path in (CODE_ROOT / "config.default.yaml", data_home() / "config.yaml"):
        if not path.is_file():
            continue
        with path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        if not isinstance(data, dict):
            raise ValueError(f"{path.name} must be a YAML mapping")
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


def format_note(data: dict, body: str) -> str:
    """Frontmatter (key order kept) followed by the untouched body."""
    fm = yaml.dump(data, Dumper=_NoAliasDumper, sort_keys=False, allow_unicode=True,
                   default_flow_style=False)
    return FM_DELIM + fm + FM_DELIM + body


def write_note(path: Path, data: dict, body: str) -> None:
    path.write_text(format_note(data, body), encoding="utf-8")


def parse_date(value: str) -> dt.date:
    return dt.date.fromisoformat(value)


def today() -> dt.date:
    return dt.date.today()


def fail(msg: str, code: int = 1) -> None:
    print(f"ERROR {msg}", file=sys.stderr)
    sys.exit(code)
