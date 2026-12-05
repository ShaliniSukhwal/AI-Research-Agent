
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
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

            tools = await session.list_tools()

            print("\nConnected to MCP Server!")
            print("Available tools:")

            for tool in tools.tools:
                print(f"- {tool.name}")


            print("\n--- Dataset Summary ---")

            summary = await session.call_tool(
                "dataset_summary",
                arguments={"filename": "employees.csv"}
            )

            for item in summary.content:
                if item.type == "text":
                    print(item.text)

            print("\n--- Salary Statistics ---")

            stats = await session.call_tool(
                "numeric_statistics",
                arguments={
                    "filename": "employees.csv",
                    "column": "Salary"
                }
            )

            for item in stats.content:
                if item.type == "text":
                    print(item.text)



if __name__ == "__main__":
    asyncio.run(main())
