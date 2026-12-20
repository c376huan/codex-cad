"""Exercise the actual project command without contacting Autodesk or a model."""

import asyncio
import json
import os
import tomllib
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]


def test_local_mcp_configuration(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    servers = tomllib.loads((ROOT / ".codex/config.toml").read_text())["mcp_servers"]
    assert servers["fusion"] == {"url": "http://127.0.0.1:27182/mcp"}
    config = servers["claude-cad"]
    clients = json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]
    assert clients["fusion"] == {"type": "http", **servers["fusion"]}
    claude = clients["claude-cad"]
    assert config["args"] == claude["args"]
    assert config["command"] == claude["command"] == "uv"
    assert config["args"][-1] == claude["args"][-1] == "claude-cad-server"
    params = StdioServerParameters(
        command=config["command"],
        args=config["args"],
        env={"PATH": os.environ["PATH"], "CLAUDE_CAD_STATE_DIR": str(tmp_path)},
    )

    async def check():
        async with asyncio.timeout(config["startup_timeout_sec"]):
            async with stdio_client(params) as (reader, writer):
                async with ClientSession(reader, writer) as session:
                    info = await session.initialize()
                    assert info.server_info.name == "claude-cad"
                    names = {tool.name for tool in (await session.list_tools()).tools}
                    assert {
                        "fusion_status", "get_inbox", "get_context_bundle",
                        "start_revision", "begin_edit", "finish_edit", "submit_for_review",
                    } <= names

    asyncio.run(check())
