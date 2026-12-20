"""Verify a local install without loading a user design or reading bridge credentials."""

import asyncio
import json
import os
import sys
import tempfile
import tomllib
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent


async def check():
    os.chdir(ROOT)
    addin = ROOT / "addin" / "ClaudeCAD"
    if not all((addin / name).is_file() for name in ("ClaudeCAD.py", "ClaudeCAD.manifest")):
        raise SystemExit("Missing Fusion add-in. Extract the entire project and retry.")
    servers = tomllib.loads((ROOT / ".codex/config.toml").read_text())["mcp_servers"]
    claude = json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]
    local = servers["claude-cad"]
    args = ["run", "--no-sync", "--no-cache", "claude-cad-server"]
    for entry in (local, claude["claude-cad"]):
        if entry["command"] != "uv" or entry["args"] != args:
            raise SystemExit("Unexpected server command. Check the project configuration.")
    with tempfile.TemporaryDirectory() as folder:
        params = StdioServerParameters(
            command="uv", args=args,
            env={"PATH": os.environ["PATH"], "CLAUDE_CAD_STATE_DIR": folder},
        )
        async with asyncio.timeout(60):
            async with stdio_client(params) as (reader, writer):
                async with ClientSession(reader, writer) as session:
                    info = await session.initialize()
                    tools = {item.name for item in (await session.list_tools()).tools}
                    required = {"fusion_status", "get_inbox", "begin_edit", "finish_edit"}
                    if info.server_info.name != "claude-cad" or not required <= tools:
                        raise SystemExit("Unexpected MCP server or missing CAD tools.")
    print(f"Local server ready ({len(tools)} tools). Fusion has not been contacted.")
    if sys.platform not in ("darwin", "win32"):
        print("Desktop Fusion requires Windows or macOS. Only local server checks apply here.")
        return
    print("1. Open Fusion > Utilities > Add-Ins. Add this folder and run Claude CAD:")
    print(addin)
    print("2. Enable Fusion MCP Server in Preferences > General > API.")
    print("3. Open this project in Codex or Claude Code. Check both servers with /mcp.")
    print('4. Ask: "Use fusion_status to name the open design without changing it."')


if __name__ == "__main__":
    asyncio.run(check())
