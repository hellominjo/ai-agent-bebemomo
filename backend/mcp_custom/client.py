import os
import asyncio
import json
import time

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8001/mcp"
)

KAKAO_MCP_SERVER_URL = "https://playmcp.kakao.com/mcp"

IS_CLOUD_RUN = bool(os.getenv("K_SERVICE"))


# ==================================================
# MCP 연결 오류 분석
# ==================================================

def get_error_details(error: Exception) -> dict:

    details = {
        "error_type": type(error).__name__,
        "message": str(error)
    }

    # MCP SDK의 ExceptionGroup 내부 오류 확인
    if isinstance(error, BaseExceptionGroup):

        details["errors"] = [
            get_error_details(item)
            for item in error.exceptions
        ]

    response = getattr(error, "response", None)

    if response is not None:
        details["http_status"] = response.status_code

    return details


# ==================================================
# MCP Tool 호출
# ==================================================

async def call_mcp_tool(
    tool_name: str,
    arguments: dict,
    server_url: str = MCP_SERVER_URL,
    headers: dict | None = None
) -> dict:

    start_time = time.perf_counter()

    # 카카오 MCP는 Cloud Run에서만 호출
    if (
        server_url.rstrip("/") == KAKAO_MCP_SERVER_URL
        and not IS_CLOUD_RUN
    ):
        return {
            "tool": tool_name,
            "arguments": arguments,
            "result": {
                "status": "skipped",
                "message": "Cloud Run에서만 카카오 MCP를 호출합니다."
            },
            "status": "skipped",
            "elapsed_ms": 0
        }

    try:

        async with streamablehttp_client(
            server_url,
            headers=headers
        ) as (read, write, _):

            async with ClientSession(read, write) as session:

                # MCP Server 초기화
                await session.initialize()

                # MCP Tool 호출
                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                # MCP 응답 데이터 추출
                data = getattr(
                    result,
                    "structuredContent",
                    None
                )

                # SDK 버전에 따른 Text 응답 처리
                if data is None:

                    data = {}

                    for content in result.content:

                        if content.type == "text":

                            try:
                                data = json.loads(content.text)

                            except json.JSONDecodeError:
                                data = {
                                    "message": content.text
                                }

                            break

                # MCP 반환 구조 정리
                if isinstance(data, dict):

                    if isinstance(data.get("result"), dict):
                        data = data["result"]

                # 실행 상태 확인
                is_error = result.isError or (
                    isinstance(data, dict)
                    and data.get("status") == "error"
                )

                # 실행 시간 계산
                elapsed_ms = round(
                    (time.perf_counter() - start_time) * 1000
                )

                # Frontend MCP Debug 응답
                return {
                    "tool": tool_name,
                    "arguments": arguments,
                    "result": data,
                    "status": (
                        "error" if is_error else "success"
                    ),
                    "elapsed_ms": elapsed_ms
                }

    except Exception as e:

        return {
            "tool": tool_name,
            "arguments": arguments,
            "result": {
                "status": "error",
                **get_error_details(e)
            },
            "status": "error",
            "elapsed_ms": round(
                (time.perf_counter() - start_time) * 1000
            )
        }


# ==================================================
# 카카오 MCP 연결 및 Tool 목록 조회
# ==================================================

async def kakao_mcp() -> dict:

    if not IS_CLOUD_RUN:

        return {
            "status": "skipped",
            "environment": "local",
            "message": "Cloud Run에서만 실행됩니다."
        }

    start_time = time.perf_counter()

    try:

        async with streamablehttp_client(
            KAKAO_MCP_SERVER_URL
        ) as (read, write, _):

            async with ClientSession(read, write) as session:

                # 카카오 MCP 초기화
                await session.initialize()

                # 카카오 MCP Tool 목록 조회
                tools = await session.list_tools()

                return {
                    "status": "success",
                    "environment": "cloud_run",
                    "server_url": KAKAO_MCP_SERVER_URL,
                    "tool_count": len(tools.tools),
                    "tools": [
                        {
                            "name": tool.name,
                            "description": tool.description,
                            "input_schema": tool.inputSchema
                        }
                        for tool in tools.tools
                    ],
                    "elapsed_ms": round(
                        (time.perf_counter() - start_time) * 1000
                    )
                }

    except Exception as e:

        return {
            "status": "error",
            "environment": "cloud_run",
            "server_url": KAKAO_MCP_SERVER_URL,
            **get_error_details(e),
            "elapsed_ms": round(
                (time.perf_counter() - start_time) * 1000
            )
        }


# ==================================================
# 기존 MCP Server 연결 및 CLI 테스트
# ==================================================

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


# ==================================================
# CLI 실행
# ==================================================

if __name__ == "__main__":
    asyncio.run(main())