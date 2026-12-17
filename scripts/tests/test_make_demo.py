import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]


def run(*args, home):
    return subprocess.run([sys.executable, str(SCRIPTS / args[0]), *args[1:]], capture_output=True, text=True,
                          env={**os.environ, "CAIRN_HOME": str(home)})


@pytest.mark.parametrize("subject", ["js", "econ"])
def test_demo_is_valid_and_matches_its_log(tmp_path, subject):
    home = tmp_path / "demo"
    assert run("make_demo.py", str(home), "--subject", subject, "--today", "2026-12-16", home=home).returncode == 0
    assert run("validate.py", subject, home=home).returncode == 0
    assert "0 concept(s) differ" in run("cairn.py", "rebuild", subject, "--check", home=home).stdout
    roadmap = (home / f"vault/subjects/{subject}/roadmap.md").read_text()
    assert roadmap.count("Result: passed") >= 2  # stage 1 fully passed: ready for a stage exam
    assert run("make_demo.py", str(home), home=home).returncode == 1  # never over existing data


def test_examples_match_the_demo(tmp_path):
    # examples/ is copied from make_demo output; regenerate it when this fails
    home = tmp_path / "demo"
    assert run("make_demo.py", str(home), "--today", "2026-12-17", home=home).returncode == 0
    examples = SCRIPTS.parent / "examples"
    files = [p for p in examples.rglob("*") if p.is_file() and p != examples / "README.md"]
    assert len(files) == 8
    for p in files:
        assert p.read_text() == (home / p.relative_to(examples)).read_text(), p
