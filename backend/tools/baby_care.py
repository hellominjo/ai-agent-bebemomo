
from datetime import date, datetime
from zoneinfo import ZoneInfo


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
        stage_name = "새로운 환경에 적응하기"
        stage_description = "아기와 가족이 서로 적응하는 시기"
        care_focus = [
            "수유 및 배변 기록",
            "안전한 수면 환경 유지",
            "아기의 건강 상태 관찰"
        ]

    elif day_count <= 60:
        stage = "discovery"
        stage_name = "조금씩 알아가는 우리 아기"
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
        stage_description = "첫 100일을 지나 새로운 성장을 이어가는 시기"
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
