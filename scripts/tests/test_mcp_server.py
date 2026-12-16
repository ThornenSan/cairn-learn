"""The MCP server: tools are listed, call through to cairn.py, and report errors to the model."""
from __future__ import annotations

import pytest
from mcp import Client

from cairn_common import read_note
from mcp_server import mcp

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def home(vault, monkeypatch):
    monkeypatch.setenv("CAIRN_HOME", str(vault.root))
    return vault


def text(result) -> str:
    return "".join(c.text for c in result.content)


async def test_tools_cover_every_cli_write(home):
    async with Client(mcp) as client:
        names = {t.name for t in (await client.list_tools()).tools}
    assert {"home", "due", "validate", "dashboard", "render_roadmap", "concepts", "projects",
            "rebuild", "record_review", "set_status", "add_mistake", "fix_mistake", "save_explanation",
            "write_session_log", "update_profile", "record_result", "roadmap_change",
            "create_project", "update_project", "finish_project", "init", "backup"} <= names


async def test_a_wrap_up_through_mcp(home):
    async with Client(mcp) as client:
        r = await client.call_tool("record_review", {"subject": "rust", "concept": "rust-ownership",
                                                     "rating": 3, "skill": "learn", "date": "2026-10-13"})
        assert not r.is_error and "known_eligible=false" in text(r)
        r = await client.call_tool("save_explanation", {"subject": "rust", "concept": "rust-ownership",
                                                        "text": "One owner per value."})
        assert not r.is_error
        r = await client.call_tool("write_session_log", {
            "subject": "rust", "skill": "learn", "agent": "test", "duration_min": 10,
            "text": "## Summary\nOwnership.\n", "date": "2026-10-13"})
        assert text(r).endswith("2026-10-13-learn.md")
        assert not (await client.call_tool("render_roadmap", {"subject": "rust"})).is_error
        assert text(await client.call_tool("validate", {"subject": "rust"})) == "OK"
        assert "subject=rust" in text(await client.call_tool("due", {"summary": True}))
    assert "One owner per value." in read_note(home.concept("rust-ownership"))[1]


async def test_refusals_reach_the_model(home):
    async with Client(mcp) as client:
        r = await client.call_tool("set_status", {"subject": "rust", "concept": "rust-variables",
                                                  "status": "learning"})
        assert r.is_error and "not allowed" in text(r)
        r = await client.call_tool("record_review", {"subject": "rust", "concept": "rust-ownership",
                                                     "rating": 5})
        assert r.is_error  # rejected by the input schema before the tool runs
