
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def _call_mcp_tool(tool_name: str, arguments: dict):
    server = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "backend.app.mcp_servers.data_analysis_server",
        ],
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments=arguments,
            )

            if result.isError:
                raise RuntimeError("MCP tool execution failed")

            return "\n".join(
                item.text
                for item in result.content
                if item.type == "text"
            )


def call_mcp_tool(tool_name: str, arguments: dict):
    """Synchronous wrapper for LangGraph."""

    allowed_tools = {
        "dataset_summary",
        "numeric_statistics",
    }

    if tool_name not in allowed_tools:
        raise ValueError("MCP tool is not allowed")

    return asyncio.run(
        _call_mcp_tool(tool_name, arguments)
    )
