from __future__ import annotations


def node_line(text: str, cid: str) -> str:
    return next(line for line in text.splitlines() if f"[[{cid}]]" in line)


def changed_lines(before: str, after: str) -> list[int]:
    a, b = before.splitlines(keepends=True), after.splitlines(keepends=True)
    assert len(a) == len(b)
    return [i for i, (x, y) in enumerate(zip(a, b)) if x != y]


def test_in_sync_roadmap_is_left_alone(vault):
    before = vault.roadmap.read_bytes()
    r = vault.run("render_roadmap.py", "rust")
    assert r.returncode == 0, r.stdout
    assert r.stdout.strip() == "OK"
    assert vault.roadmap.read_bytes() == before


def test_markers_updated_correctly(vault):
    vault.write_concept("rust-ownership", status="known")     # [ ] learning -> [x] known
    vault.write_concept("rust-variables", status="learning")  # [x] -> [ ] (checkbox flips back)
    vault.write_concept("rust-macros", depth="optional", status="learning")
    r = vault.run("render_roadmap.py", "rust")
    assert r.returncode == 0, r.stdout
    text = vault.roadmap.read_text()
    assert node_line(text, "rust-ownership") == "- [x] [[rust-ownership]] · core · known"
    assert node_line(text, "rust-variables") == "- [ ] [[rust-variables]] · core · learning"
    assert node_line(text, "rust-macros") == (
        "- [ ] [[rust-macros]] · optional · learning · resource: "
        "[The Book ch. 19](https://doc.rust-lang.org/book/ch19-06-macros.html)")
    assert "updated rust-ownership: [ ] learning → [x] known" in r.stdout


def test_unrelated_text_untouched(vault):
    # Extra prose, result lines and CRLF endings must survive byte-for-byte.
    original = vault.roadmap.read_text().replace(
        "Proof: quiz · Result: —", "Proof: quiz · Result: passed 2026-10-20\nSome note · core · known")
    original = original.replace("\n", "\r\n")
    vault.roadmap.write_bytes(original.encode())
    vault.write_concept("rust-ownership", status="known")
    assert vault.run("render_roadmap.py", "rust").returncode == 0
    after = vault.roadmap.read_bytes().decode()
    lines = after.splitlines(keepends=True)
    changed = changed_lines(original, after)
    assert len(changed) == 1
    assert lines[changed[0]] == "- [x] [[rust-ownership]] · core · known\r\n"


def test_unknown_node_ids_reported(vault):
    text = vault.roadmap.read_text().replace(
        "## Changelog", "- [ ] [[rust-ghost]] · core · new\n\n## Changelog")
    vault.roadmap.write_text(text)
    vault.write_concept("rust-ownership", status="known")
    r = vault.run("render_roadmap.py", "rust")
    assert r.returncode == 1
    assert "ERROR unknown node rust-ghost" in r.stdout
    # Known nodes are still synced; the unknown line is left as is.
    after = vault.roadmap.read_text()
    assert node_line(after, "rust-ownership").endswith("· known")
    assert node_line(after, "rust-ghost") == "- [ ] [[rust-ghost]] · core · new"


def test_check_reports_stale_and_writes_nothing(vault):
    vault.write_concept("rust-ownership", status="known")
    before = vault.roadmap.read_bytes()
    r = vault.run("render_roadmap.py", "rust", "--check")
    assert r.returncode == 1
    assert "STALE rust-ownership: [ ] learning → [x] known" in r.stdout
    assert vault.roadmap.read_bytes() == before


def test_check_passes_when_current(vault):
    r = vault.run("render_roadmap.py", "rust", "--check")
    assert r.returncode == 0
    assert r.stdout.strip() == "OK"


def test_missing_roadmap_exits_nonzero(vault):
    vault.roadmap.unlink()
    assert vault.run("render_roadmap.py", "rust").returncode == 1
