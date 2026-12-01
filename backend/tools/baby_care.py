import os

from calendar import monthrange
from datetime import timedelta

from datetime import date, datetime
from zoneinfo import ZoneInfo

from mcp_custom.client import (
    call_mcp_tool,
    kakao_mcp,
    KAKAO_MCP_SERVER_URL
)

def get_baby_care_stage(
    baby_name: str,
    birth_date: str
) -> dict:
    """
    아기의 이름 또는 애칭과 출생일을 기반으로
    생후 일수, 성장 주차, 첫 100일 돌봄 구간을 반환합니다.

    Args:
        baby_name: 아기 이름 또는 애칭
        birth_date: 출생일 (YYYY-MM-DD)

    Returns:
        아기의 성장 정보 및 돌봄 구간
    """

    baby_name = baby_name.strip()

    if not baby_name or len(baby_name) > 30:
        return {
            "status": "error",
            "message": "아기 이름 또는 애칭을 확인해주세요."
        }

    try:
        birth = date.fromisoformat(birth_date)
    except ValueError:
        return {
            "status": "error",
            "message": "출생일은 YYYY-MM-DD 형식으로 입력해주세요."
        }

    today = datetime.now(
        ZoneInfo("Asia/Seoul")
    ).date()

    age_days = (today - birth).days

    if age_days < 0:
        return {
            "status": "error",
            "message": "출생일은 미래일 수 없습니다."
        }

    day_count = age_days + 1

    # 첫 100일 돌봄 구간 분류
    if day_count <= 7:
        stage = "first_meeting"
        stage_name = "세상과의 첫 만남"
        stage_description = "아기와 가족이 처음 만나는 시기"
        care_focus = [
            "수유 상태 관찰",
            "체온 및 배변 상태 확인",
            "안전한 수면 환경 확인"
        ]

    elif day_count <= 28:
        stage = "adaptation"
        stage_name = "새로운 환경에 적응중"
        stage_description = "아기와 가족이 서로 적응하는 시기"
        care_focus = [
            "수유 및 배변 기록",
            "안전한 수면 환경 유지",
            "아기의 건강 상태 관찰"
        ]

    elif day_count <= 60:
        stage = "discovery"
        stage_name = "조금씩 알아가는 단계"
        stage_description = "아기의 성장과 변화를 알아가는 시기"
        care_focus = [
            "수유 및 수면 기록",
            "예방접종 일정 확인",
            "아기와의 상호작용"
        ]

    elif day_count <= 100:
        stage = "daily_routine"
        stage_name = "함께 만들어가는 일상"
        stage_description = "아기와 가족의 일상을 만들어가는 시기"
        care_focus = [
            "성장 변화 관찰",
            "아기와의 상호작용",
            "가족 돌봄 루틴 점검"
        ]

    else:
        stage = "after_100_days"
        stage_name = "첫 100일 이후"
        stage_description = "100일을 지나 새로운 성장을 이어가는 시기"
        care_focus = [
            "성장 및 발달 관찰",
            "예방접종 일정 확인",
            "지속적인 건강 관리"
        ]

    return {
        "status": "success",
        "baby_name": baby_name,
        "birth_date": birth.isoformat(),
        "today": today.isoformat(),

        "age_days": age_days,
        "age_weeks": age_days // 7,
        "remaining_days": age_days % 7,
        "day_count": day_count,

        "stage": stage,
        "stage_name": stage_name,
        "stage_description": stage_description,
        "care_focus": care_focus,

        "days_until_day_100": max(0, 100 - day_count),
        "progress_percent": min(100, day_count),

        "stage_type": "service_content_group",

        "message": f"{baby_name}와 함께한지 {day_count}일째",

        "disclaimer": (
            "돌봄 구간은 BebeMomo의 서비스 콘텐츠 분류이며 "
            "의학적 발달 단계나 진단 기준이 아닙니다."
        )
    }


# ==================================================
# 월 단위 날짜 계산
# ==================================================

def add_months(value: date, months: int) -> date:

    month_index = value.month - 1 + months

    year = value.year + month_index // 12
    month = month_index % 12 + 1

    day = min(
        value.day,
        monthrange(year, month)[1]
    )

    return date(year, month, day)


# ==================================================
# 예방접종 일정 조회
# ==================================================

def get_vaccination_schedule(
    baby_name: str,
    birth_date: str
) -> dict:
    """
    아기의 출생일을 기준으로 첫 100일 동안의
    표준 예방접종 시기를 안내합니다.

    [대화 원칙]
    - 기존 대화에서 확인한 아기 이름과 출생일을 활용합니다.
    - 이미 확인한 아기 정보는 다시 질문하지 않습니다.
    - 접종 이력이 없으면 접종 완료 여부를 추정하지 않습니다.
    - 실제 접종일은 의료기관 확인이 필요하다고 안내합니다.
    - 톡캘린더 일정 등록 전 사용자 확인을 받습니다.
    - 일정 등록은 접종 예약을 의미하지 않습니다.

    [입력값]
    baby_name: 아기 이름 또는 애칭
    birth_date: 출생일 YYYY-MM-DD


    [카카오 MCP 연동 가이드]

    1. 예방접종 일정 등록
    - calendar_suggestion 데이터를 활용합니다.
    - 일정명, 날짜, 종일 여부를 안내합니다.
    - 기본 리마인드는 1일 전(1440분)입니다.
    - 일정 등록과 완료 메시지 전송에 대한
      사용자 동의를 확인합니다.
    - 동의 후 톡캘린더 MCP를 호출합니다.

    2. 리마인드 설정
    - 톡캘린더 MCP가 reminders를 지원하면
      해당 값을 함께 전달합니다.
    - 알림 설정 성공 여부를 확인합니다.
    - 지원하지 않는 경우 사용자에게 안내합니다.

    3. 등록 완료 메시지 전송
    - 톡캘린더 일정 등록 성공 이후에만
      카카오톡 나와의 채팅방 MCP를 호출합니다.
    - completion_notification.message를 활용합니다.
    - 메시지 형식과 줄바꿈을 유지합니다.
    - 리마인드 설정이 확인되지 않았다면
      메시지의 알림 문구를 실제 결과에 맞게 수정합니다.

    4. 오류 처리
    - 일정 등록 실패 시 완료 메시지를 보내지 않습니다.
    - 메시지 전송 실패 시 일정을 다시 등록하지 않습니다.
    - 일정 등록, 리마인드 설정, 메시지 전송 결과를
      각각 구분하여 안내합니다.
    - 동일한 일정을 중복 등록하지 않습니다.
    """

    baby_name = baby_name.strip()

    if not baby_name:
        return {
            "status": "error",
            "message": "아기 이름을 알려주세요."
        }

    today = datetime.now(
        ZoneInfo("Asia/Seoul")
    ).date()

    try:
        born = date.fromisoformat(birth_date)

    except ValueError:
        return {
            "status": "error",
            "message": "출생일 형식이 올바르지 않습니다."
        }

    if born > today:
        return {
            "status": "error",
            "message": "출생일은 미래일 수 없습니다."
        }

    age_days = (today - born).days

    # 첫 100일 기준 표준 예방접종 일정
    schedules = [
        {
            "code": "HepB",
            "name": "B형간염",
            "dose": "1차",
            "period": "출생 시",
            "reference_date": born
        },
        {
            "code": "BCG",
            "name": "결핵",
            "dose": "1회",
            "period": "생후 4주 이내",
            "reference_date": born + timedelta(days=28)
        },
        {
            "code": "HepB",
            "name": "B형간염",
            "dose": "2차",
            "period": "생후 1개월 (단독백신 기준)",
            "reference_date": add_months(born, 1)
        }
    ]

    two_month_date = add_months(born, 2)

    two_month_vaccines = [
        ("DTaP", "디프테리아·파상풍·백일해"),
        ("IPV", "폴리오"),
        ("Hib", "b형 헤모필루스인플루엔자"),
        ("PCV", "폐렴구균"),
        ("RV", "로타바이러스")
    ]

    for code, name in two_month_vaccines:

        schedules.append({
            "code": code,
            "name": name,
            "dose": "1차",
            "period": "생후 2개월",
            "reference_date": two_month_date
        })

    result = []

    # 접종 기준일까지 남은 일수 계산
    for item in schedules:

        reference_date = item["reference_date"]

        days_until = (
            reference_date - today
        ).days

        if days_until < 0:
            timing = "check_history"
            timing_label = "접종 이력 확인"

        elif days_until == 0:
            timing = "today"
            timing_label = "오늘 기준일"

        else:
            timing = "upcoming"
            timing_label = f"D-{days_until}"

        result.append({
            "code": item["code"],
            "name": item["name"],
            "dose": item["dose"],
            "period": item["period"],
            "reference_date": reference_date.isoformat(),
            "days_until": days_until,
            "timing": timing,
            "timing_label": timing_label,

            # 실제 접종 여부는 별도로 확인
            "vaccination_status": "unknown"
        })

    past = [
        item for item in result
        if item["timing"] == "check_history"
    ]

    due_today = [
        item for item in result
        if item["timing"] == "today"
    ]

    upcoming = [
        item for item in result
        if item["timing"] == "upcoming"
    ]

    # 가장 가까운 예정 기준일
    next_date = min(
        (
            item["reference_date"]
            for item in upcoming
        ),
        default=None
    )

    next_vaccinations = [
        item for item in upcoming
        if item["reference_date"] == next_date
    ]


    calendar_suggestion = None

    if next_date:

        vaccination_period = next_vaccinations[0]["period"]

        formatted_date = date.fromisoformat(next_date)

        display_date = (
            f"{formatted_date.year}년 "
            f"{formatted_date.month}월 "
            f"{formatted_date.day}일"
        )

        calendar_suggestion = {
            "title": f"{baby_name} 예방접종 일정 확인",
            "date": next_date,
            "all_day": True,

            # 1일 전 리마인드 (분 단위)
            "reminders": [1440],
            "reminder_label": "1일 전",

            "requires_confirmation": True,

            "description": (
                f"{vaccination_period}\n"
                "예방접종 이력 및 "
                "의료기관 접종 가능 여부 확인"
            ),

            # 등록 완료 후 카카오톡 메시지
            "completion_notification": {
                "enabled": True,
                "channel": "kakao_self_chat",
                "send_after": "calendar_created",
                "requires_confirmation": True,
                "message": (
                    "👶 BebeMomo\n\n"
                    "예방접종 일정 등록 완료 💗\n\n"
                    "━━━━━━━━━━━━━━\n\n"
                    f"{baby_name}의 예방접종 일정 확인을 "
                    "톡캘린더에 등록했어요.\n\n"
                    f"📅 {display_date}\n"
                    "⏰ 종일\n"
                    f"💉 {vaccination_period} 예방접종\n"
                    "🔔 1일 전 알림\n\n"
                    "방문 전 의료기관에 접종 가능 여부를 "
                    "확인해주세요.\n\n"
                    "아기의 첫 100일, 엄마의 새로운 100일.\n"
                    "베베모모가 함께할게요."
                )
            }
        }

    return {
        "status": "success",
        "baby_name": baby_name,
        "birth_date": birth_date,
        "today": today.isoformat(),
        "age_days": age_days,
        "day_count": age_days + 1,

        "scope": "first_100_days",
        "schedule_type": "standard_reference",

        "past": past,
        "due_today": due_today,
        "upcoming": upcoming,

        "next_vaccination_date": next_date,
        "next_vaccinations": next_vaccinations,

        "calendar_suggestion": calendar_suggestion,

        "source": {
            "name": "질병관리청 예방접종도우미",
            "version": "2026",
            "url": "https://nip.kdca.go.kr/"
        },

        "message": (
            f"{baby_name}의 예방접종 기준일을 확인했어요."
        ),

        "disclaimer": (
            "표준 접종 시기를 기준으로 제공하는 참고 정보입니다. "
            "접종 이력, 혼합백신 종류 및 건강 상태에 따라 "
            "실제 일정은 달라질 수 있습니다. "
            "의료기관에 접종 일정을 확인해주세요."
        )
    }

# ==================================================
# 예방접종 일정 등록
# ==================================================

async def register_vaccination_schedule(
    baby_name: str,
    birth_date: str
) -> dict:
    """
    아기의 예방접종 일정을 톡캘린더에 등록하고,
    1일 전 리마인드를 설정합니다.

    일정 등록 성공 후 카카오톡 나와의 채팅방에
    등록 완료 메시지를 전송합니다.

    사용자의 최종 동의를 받은 후 실행합니다.
    """

    # 1. 예방접종 일정 조회
    schedule = get_vaccination_schedule(
        baby_name=baby_name,
        birth_date=birth_date
    )

    if schedule.get("status") != "success":
        return schedule

    calendar = schedule.get("calendar_suggestion")

    if not calendar:
        return {
            "status": "error",
            "message": "등록할 예방접종 일정이 없어요."
        }

    # 2. Local 환경 테스트
    if not os.getenv("K_SERVICE"):

        return {
            "status": "mock",
            "environment": "local",
            "calendar": calendar,
            "calendar_registered": False,
            "reminder_registered": False,
            "notification_sent": False
        }

    # 3. 카카오 MCP 연결 확인
    connection = await test_kakao_mcp()

    if connection.get("status") != "success":

        return {
            "status": "error",
            "environment": "cloud_run",
            "message": "카카오 MCP에 연결하지 못했어요.",
            "calendar_registered": False,
            "reminder_registered": False,
            "notification_sent": False,
            "connection": connection
        }

    # 4. 실제 카카오 MCP Tool 연동 준비
    return {
        "status": "pending",
        "environment": "cloud_run",
        "message": "카카오 MCP Tool 연동 설정이 필요해요.",
        "calendar": calendar,
        "calendar_registered": False,
        "reminder_registered": False,
        "notification_sent": False,
        "available_tools": connection.get("tools", [])
    }