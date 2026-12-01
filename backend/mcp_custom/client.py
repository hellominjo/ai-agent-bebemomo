
import asyncio
import json

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


MCP_SERVER_URL = "http://127.0.0.1:8001/mcp"

async def main():

    async with streamablehttp_client(
        MCP_SERVER_URL
    ) as (read, write, _):

        async with ClientSession(read, write) as session:

            # 1. MCP Server 초기화
            await session.initialize()

            print("[SUCCESS] MCP Server Connected")

            # 2. Tool 목록 조회
            tools = await session.list_tools()

            print("\n[Available Tools]")

            for tool in tools.tools:
                print(f"- {tool.name}")

            # 3. 아기 생후 일수 조회
            baby_result = await session.call_tool(
                "get_baby_age",
                arguments={
                    "birth_date": "2026-11-01"
                }
            )

            print("\n[Baby Age Result]")

            print(
                json.dumps(
                    baby_result.model_dump(mode="json"),
                    ensure_ascii=False,
                    indent=2
                )
            )

            # 4. 가족 돌봄 계획 생성
            care_result = await session.call_tool(
                "create_family_care_plan",
                arguments={
                    "rest_minutes": 60
                }
            )

            print("\n[Family Care Result]")

            print(
                json.dumps(
                    care_result.model_dump(mode="json"),
                    ensure_ascii=False,
                    indent=2
                )
            )


if __name__ == "__main__":
    asyncio.run(main())
