"""Round trip through a real stdio child process with the optional MCP SDK."""

import asyncio
import json
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

MCP_AVAILABLE = find_spec("mcp") is not None
if MCP_AVAILABLE:
    from mcp import ClientSession, StdioServerParameters, stdio_client


@unittest.skipUnless(MCP_AVAILABLE, "Install the optional mcp extra for the stdio test.")
class McpTests(unittest.IsolatedAsyncioTestCase):
    async def test_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tests = "".join(
                f'<testcase name="case_{n}" classname="x"><error>private trace</error></testcase>'
                for n in range(12)
            )
            (root / "1.xml").write_text(f"<testsuite>{tests}</testsuite>", encoding="utf-8")
            params = StdioServerParameters(
                command=sys.executable, args=["-B", "-m", "stillred", "mcp", directory]
            )
            async with asyncio.timeout(45), stdio_client(params) as (read, write):
                async with ClientSession(read, write) as client:
                    await client.initialize()
                    tools = (await client.list_tools()).tools
                    self.assertEqual([t.name for t in tools], ["rerun_evidence"])
                    self.assertTrue(tools[0].annotations.read_only_hint)
                    self.assertFalse(tools[0].input_schema["additionalProperties"])
                    (root / "1.xml").unlink()
                    default = await client.call_tool("rerun_evidence")
                    self.assertFalse(default.is_error)
                    first = json.loads(default.content[0].text)
                    self.assertEqual(first["group"], "unresolved")
                    self.assertEqual(first["next_offset"], 10)
                    clear = await client.call_tool("rerun_evidence", {"group": "verified"})
                    self.assertFalse(clear.is_error)
                    self.assertEqual(json.loads(clear.content[0].text)["items"], [])
                    for offset, count, after in [(0, 10, 10), (10, 2, None)]:
                        result = await client.call_tool("rerun_evidence", {"offset": offset})
                        self.assertFalse(result.is_error)
                        text = result.content[0].text
                        self.assertNotIn("private trace", text)
                        data = json.loads(text)
                        self.assertEqual(data["unresolved_count"], 12)
                        self.assertEqual(len(data["items"]), count)
                        self.assertEqual(data["next_offset"], after)
                    for args in [
                        {"offset": -1},
                        {"offset": True},
                        {"offset": 0.5},
                        {"offset": "0"},
                        {"path": "."},
                        {"group": "oops"},
                    ]:
                        result = await client.call_tool("rerun_evidence", args)
                        self.assertTrue(result.is_error, args)
