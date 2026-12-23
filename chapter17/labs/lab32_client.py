import asyncio
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl

async def main():
    server = Path(__file__).with_name("lab32_server.py")
    params = StdioServerParameters(
        command=sys.executable, args=[str(server)])
    async with asyncio.timeout(15):
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as client:
                init = await client.initialize()
                print("Protocol:", init.protocolVersion)
                assert init.protocolVersion == "2025-11-25"
                tools = await client.list_tools()
                assert [t.name for t in tools.tools] == ["stock"]
                print("Tool: stock")
                result = await client.call_tool(
                    "stock", {"sku": "P1"})
                assert not result.isError
                assert result.structuredContent["count"] == 12
                print("P1 count:", result.structuredContent["count"])
                resources = await client.list_resources()
                assert any(str(r.uri) == "inventory://policy"
                           for r in resources.resources)
                r = await client.read_resource(
                    AnyUrl("inventory://policy"))
                assert "no reservations" in r.contents[0].text
                print("Resource: PASS")
                prompts = await client.list_prompts()
                assert any(p.name == "stock_summary"
                           for p in prompts.prompts)
                p = await client.get_prompt(
                    "stock_summary", {"sku": "P1"})
                assert "P1" in p.messages[0].content.text
                print("Prompt: PASS")
                bad = await client.call_tool(
                    "stock", {"sku": "UNKNOWN"})
                assert bad.isError
                print("Unknown SKU: rejected")

asyncio.run(main())
