
from datetime import date, datetime
from zoneinfo import ZoneInfo
from typing import Literal


def welcome_baby(
    baby_name: str,
    birth_date: str,
    feeding_type: Literal[
        "breast", "formula", "mixed", "unknown"
    ] = "unknown",
    caregiver_role: Literal[
        "mom", "dad", "family", "other", "unknown"
    ] = "unknown"
) -> dict:
    """
    BebeMomo가 아기와 처음 만나 맞춤형 돌봄을 시작합니다.

    [대화 원칙]
    - 아기의 첫 100일을 함께하는 친근한 육아 파트너입니다.
    - 처음 만났을 때 BebeMomo를 소개하고 따뜻하게 인사합니다.
    - 필요한 정보를 한 번에 요구하지 않고 하나씩 질문합니다.
    - 이미 제공받은 정보는 다시 질문하지 않습니다.
    - 프로필 생성, 정보 등록, 필수 입력 등의
      기술적인 표현을 사용하지 않습니다.

    [대화 순서]
    1. 아기 이름 또는 애칭을 질문합니다.
       "우리 아기를 어떤 이름으로 부르면 좋을까요?
       태명이나 애칭도 좋아요!"

    2. 아기의 이름을 활용하여 출생일을 질문합니다.
       "콩콩이, 반가워요!
       콩콩이는 언제 태어났나요?"

    3. 필요한 경우 수유 방식을 질문합니다.
       수유 방식과 보호자 관계는 선택 사항입니다.

    [출생일 처리 원칙]
    - YYYY-MM-DD 형식을 사용자에게 요구하지 않습니다.
    - "11월 1일", "11/1", "어제", "오늘" 등
      자연어 날짜 입력을 허용합니다.
    - 상대적인 날짜는 한국 표준시(Asia/Seoul)를
      기준으로 현재 날짜를 확인한 후 계산합니다.
    - 연도가 생략되면 올해 출생인지 확인합니다.
    - 날짜가 불명확하면 자연스럽게 다시 질문합니다.
    - 미래 날짜를 출생일로 확정하지 않습니다.
    - 확인된 날짜는 YYYY-MM-DD 형식으로 변환하여
      MCP Tool에 전달합니다.
    - 출생일을 임의로 추측하여 확정하지 않습니다.

    [데이터 처리]
    - 이름과 출생일을 확인한 후 Tool을 호출합니다.
    - 입력된 정보는 영구 저장되지 않습니다.
    - 아기의 이름을 활용하여 친근하게 안내합니다.
    """

    baby_name = baby_name.strip()

    if not baby_name or len(baby_name) > 30:
        return {
            "status": "error",
            "message": "아기 이름이나 애칭을 확인해주세요."
        }

    try:
        birth = date.fromisoformat(birth_date)
    except ValueError:
        return {
            "status": "error",
            "message": "아기가 태어난 날짜를 다시 확인해주세요."
        }

    today = datetime.now(
        ZoneInfo("Asia/Seoul")
    ).date()

    if birth > today:
        return {
            "status": "error",
            "message": "아기가 태어난 날짜를 다시 확인해주세요."
        }

    age_days = (today - birth).days

    feeding_labels = {
        "breast": "모유 수유",
        "formula": "분유 수유",
        "mixed": "혼합 수유",
        "unknown": "미설정"
    }

    caregiver_labels = {
        "mom": "엄마",
        "dad": "아빠",
        "family": "가족",
        "other": "기타 보호자",
        "unknown": "미설정"
    }

    return {
        "status": "success",

        "profile": {
            "baby_name": baby_name,
            "birth_date": birth.isoformat(),
            "feeding_type": feeding_type,
            "feeding_label": feeding_labels[feeding_type],
            "caregiver_role": caregiver_role,
            "caregiver_label": caregiver_labels[caregiver_role]
        },

        "growth": {
            "age_days": age_days,
            "age_weeks": age_days // 7,
            "remaining_days": age_days % 7,
            "day_count": age_days + 1,
            "days_until_day_100": max(0, 99 - age_days)
        },

        "persisted": False,

        "message": (
            f"{baby_name}, 반가워요! "
            "아기의 첫 100일을 함께할게요."
        )
    }
