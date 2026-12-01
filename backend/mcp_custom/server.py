import os
from datetime import date, datetime
from zoneinfo import ZoneInfo
from mcp.server.fastmcp import FastMCP
from mcp_custom.client import kakao_mcp

from tools.baby_profile import welcome_baby
from tools.baby_care import (
    get_baby_care_stage,
    get_vaccination_schedule,
    register_vaccination_schedule
)

mcp = FastMCP(
    "BebeMomo",
    host="0.0.0.0",
    port=int(os.getenv("PORT", "8001")),
    stateless_http=True,
    json_response=True
)

# ==================================================
# Baby Agent Tools
# ==================================================

#  아이정보
mcp.tool()(welcome_baby)
mcp.tool()(get_baby_care_stage)

#  예방접종
mcp.tool()(get_vaccination_schedule)
mcp.tool()(register_vaccination_schedule)


# ==================================================
# Kakao MCP Tools
# ==================================================

@mcp.tool()
async def kakao_connection() -> dict:
    """
    Cloud Run 환경에서 카카오 MCP 서버에 연결하고
    사용 가능한 Tool 목록 및 입력 스키마를 확인합니다.

    톡캘린더 일정 등록, 1일 전 리마인드 설정,
    카카오톡 나와의 채팅방 메시지 전송을 위한
    연결 상태 및 연동 가능 여부를 검증합니다.
    """

    return await kakao_mcp()

# Tool 1. 아기의 생후 일수 계산
@mcp.tool()
def get_baby_age(birth_date: str) -> dict:
    """출생일(YYYY-MM-DD)을 기준으로 아기의 생후 일수와 주차를 계산합니다."""

    today = datetime.now(
        ZoneInfo("Asia/Seoul")
    ).date()

    try:
        birthday = date.fromisoformat(birth_date)
    except ValueError:
        return {
            "error": "출생일 형식을 확인해주세요. (YYYY-MM-DD)"
        }

    age_days = (today - birthday).days

    if age_days < 0:
        return {
            "error": "출생일이 현재 날짜보다 늦을 수 없습니다."
        }

    return {
        "birth_date": birth_date,
        "today": today.isoformat(),
        "age_days": age_days,
        "age_weeks": age_days // 7,
        "day_count": age_days + 1
    }


# Tool 2. 가족 돌봄 계획 생성
@mcp.tool()
def create_family_care_plan(
    rest_minutes: int = 60
) -> dict:
    """엄마의 휴식을 지원하기 위한 가족 돌봄 계획 초안을 생성합니다."""

    if not 15 <= rest_minutes <= 180:
        return {
            "error": "휴식 시간은 15~180분으로 설정해주세요."
        }

    return {
        "title": "오늘의 가족 돌봄 플랜",
        "rest_minutes": rest_minutes,
        "tasks": [
            "가족이 아기 돌봄 교대하기",
            "젖병 세척 및 육아용품 정리",
            "엄마의 식사 및 휴식 지원"
        ],
        "requires_confirmation": True
    }


# MCP Server 실행
if __name__ == "__main__":
    print("=" * 50, flush=True)
    print("BebeMomo MCP Server", flush=True)
    print("AI Baby & Mom Care Agent", flush=True)
    print("Transport: Streamable HTTP", flush=True)
    print("Endpoint: http://localhost:8001/mcp", flush=True)
    print("=" * 50, flush=True)

    mcp.run(transport="streamable-http")
