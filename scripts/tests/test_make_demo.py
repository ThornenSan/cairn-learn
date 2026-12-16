import os
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]


def run(*args, home):
    return subprocess.run([sys.executable, str(SCRIPTS / args[0]), *args[1:]], capture_output=True, text=True,
                          env={**os.environ, "CAIRN_HOME": str(home)})


def test_demo_is_valid_and_matches_its_log(tmp_path):
    home = tmp_path / "demo"
    assert run("make_demo.py", str(home), "--today", "2026-12-16", home=home).returncode == 0
    assert run("validate.py", "econ", home=home).returncode == 0
    assert "0 concept(s) differ" in run("cairn.py", "rebuild", "econ", "--check", home=home).stdout
    roadmap = (home / "vault/subjects/econ/roadmap.md").read_text()
    assert roadmap.count("Result: passed") >= 2  # stage 1 fully passed: ready for a stage exam
    assert run("make_demo.py", str(home), home=home).returncode == 1  # never over existing data
