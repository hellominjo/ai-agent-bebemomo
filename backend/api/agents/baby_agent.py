
import re

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi import HTTPException

from api.schemas import ChatRequest
from mcp_custom.client import call_mcp_tool


# ==================================================
# 대화 키워드
# ==================================================

VACCINATION_KEYWORDS = [
    "예방접종",
    "접종",
    "백신",
    "BCG",
    "B형간염",
    "로타바이러스"
]

POSITIVE_ANSWERS = [
    "응",
    "네",
    "좋아",
    "등록해줘",
    "응 등록해줘",
    "응, 등록해줘",
    "등록해주세요",
    "등록할게",
    "등록해"
]

NEGATIVE_ANSWERS = [
    "아니",
    "아니요",
    "괜찮아",
    "등록하지마",
    "등록하지 마",
    "취소",
    "다음에 할게"
]


# ==================================================
# 공통 응답
# ==================================================

def make_reply(
    reply: str,
    tool_calls: list | None = None
) -> dict:

    return {
        "reply": reply,
        "tool_calls": tool_calls or []
    }


# ==================================================
# 출생일 변환
# ==================================================

def parse_birth_date(
    text: str,
    reference_date: date | None = None
):

    today = reference_date or datetime.now(
        ZoneInfo("Asia/Seoul")
    ).date()

    text = text.strip()

    if text == "오늘":
        return today.isoformat()

    if text == "어제":
        return (
            today - timedelta(days=1)
        ).isoformat()

    numbers = re.findall(r"\d+", text)

    if len(numbers) != 3:
        return None

    if len(numbers[0]) != 4:
        return None

    try:
        year, month, day = map(int, numbers)

        birth_date = date(year, month, day)

        # 미래 날짜 검증은 MCP Tool에서 처리
        return birth_date.isoformat()

    except ValueError:
        return None


# ==================================================
# 아기 소개 완료 여부
# ==================================================

def is_profile_completed(
    request: ChatRequest
) -> bool:

    return any(
        message.role == "assistant"
        and "함께한" in message.content
        and "생후" in message.content
        for message in request.messages
    )


# ==================================================
# 기존 대화에서 아기 정보 추출
# ==================================================

def extract_baby_profile(
    request: ChatRequest
):

    user_messages = [
        message.content.strip()
        for message in request.messages
        if message.role == "user"
    ]

    if len(user_messages) < 3:
        return None

    baby_name = user_messages[1]

    # 아기 소개가 완료된 응답 바로 앞의
    # 사용자 출생일 메시지를 사용
    for index, message in enumerate(request.messages):

        if (
            message.role == "assistant"
            and "함께한" in message.content
            and "생후" in message.content
        ):

            previous_users = [
                item.content.strip()
                for item in request.messages[:index]
                if item.role == "user"
            ]

            if len(previous_users) < 3:
                return None

            birth_date = parse_birth_date(
                previous_users[-1]
            )

            if not birth_date:
                return None

            today = datetime.now(
                ZoneInfo("Asia/Seoul")
            ).date()

            if date.fromisoformat(birth_date) > today:
                return None

            return {
                "baby_name": baby_name,
                "birth_date": birth_date
            }

    return None


# ==================================================
# 최근 Assistant 메시지 확인
# ==================================================

def get_last_assistant(
    request: ChatRequest
) -> str:

    return next(
        (
            message.content
            for message in reversed(request.messages)
            if message.role == "assistant"
        ),
        ""
    )


# ==================================================
# 1. 아기 소개 및 성장 단계 안내
# ==================================================

async def handle_baby_onboarding(
    request: ChatRequest
) -> dict:

    user_messages = [
        message.content.strip()
        for message in request.messages
        if message.role == "user"
    ]

    step = len(user_messages)

    # STEP 1. 첫 인사
    if step <= 1:

        return make_reply(
            "안녕하세요! 우리 아기의 성장을 함께할 "
            "베베모모예요 ⭐\n"
            "우리 아기를 어떤 이름으로 부르면 좋을까요? "
            "태명이나 애칭도 좋아요!"
        )

    # STEP 2. 아기 이름 확인
    baby_name = user_messages[1]

    if step == 2:

        return make_reply(
            f"{baby_name}, 만나서 반가워요 💗\n"
            f"{baby_name}는 언제 태어났나요?"
        )

    # STEP 3. 출생일 확인
    birth_date = parse_birth_date(
        user_messages[-1]
    )

    if not birth_date:

        return make_reply(
            "태어난 날짜를 연도와 함께 알려주시겠어요?\n"
            "예: 2026년 11월 1일"
        )

    # STEP 4. MCP Tool 호출
    tool_calls = []

    try:

        profile = await call_mcp_tool(
            "welcome_baby",
            {
                "baby_name": baby_name,
                "birth_date": birth_date
            }
        )

        tool_calls.append(profile)

        if profile["status"] != "success":

            return make_reply(
                profile["result"].get(
                    "message",
                    "아기 정보를 확인하지 못했어요."
                ),
                tool_calls
            )

        care = await call_mcp_tool(
            "get_baby_care_stage",
            {
                "baby_name": baby_name,
                "birth_date": birth_date
            }
        )

        tool_calls.append(care)

        if care["status"] != "success":

            return make_reply(
                care["result"].get(
                    "message",
                    "성장 정보를 확인하지 못했어요."
                ),
                tool_calls
            )

        data = care["result"]

        age_days = data["age_days"]
        age_weeks = data["age_weeks"]
        remaining_days = age_days % 7
        day_count = data["day_count"]

        stage_name = data.get(
            "stage_name", ""
        )

        stage_description = data.get(
            "stage_description", ""
        )

        care_focus = data.get(
            "care_focus", []
        )

        focus_text = "\n".join(
            f"• {item}"
            for item in care_focus
        )

        # STEP 5. Tool 결과 기반 응답
        reply = (
            f"{baby_name}와 함께한지 +{day_count}일째 \n\n"
            f"☀️성장단계 \n"
            f"- 생후 {age_days}일 | "
            f"{age_weeks}주 {remaining_days}일\n"
            f"- {stage_name}\n"
            f"- {stage_description}\n\n"
            f"📋오늘 챙길 것들\n"
            f"{focus_text}"
        )

        # 상대 날짜를 다시 해석하지 않도록
        # 확인된 출생일을 대화에 포함
        reply += f"\n\n⭐출생일: {birth_date}"

        return make_reply(
            reply,
            tool_calls
        )

    except Exception as e:

        print(
            "MCP 호출 오류:",
            type(e).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="MCP Tool 호출에 실패했습니다."
        )


# ==================================================
# 2. 예방접종 일정 안내
# ==================================================

async def handle_vaccination(
    baby_name: str,
    birth_date: str
) -> dict:

    try:

        vaccination = await call_mcp_tool(
            "get_vaccination_schedule",
            {
                "baby_name": baby_name,
                "birth_date": birth_date
            }
        )

        data = vaccination["result"]

        if vaccination["status"] != "success":

            return make_reply(
                data.get(
                    "message",
                    "예방접종 정보를 확인하지 못했어요."
                ),
                [vaccination]
            )

        reply = (
            f"{baby_name}의 예방접종 일정을 "
            "확인했어요 💗\n\n"
        )

        # 이전 접종 이력 확인
        past = data.get("past", [])

        if past:

            reply += "📋 접종 이력 확인\n"

            for item in past:

                reply += (
                    f" • {item['name']} "
                    f"{item['dose']}\n"
                )

            reply += "\n"

        # 오늘 접종 기준일
        due_today = data.get(
            "due_today", []
        )

        if due_today:

            reply += "💉 오늘 확인할 예방접종\n"

            for item in due_today:

                reply += (
                    f" • {item['name']} "
                    f"{item['dose']}\n"
                    f"  {item['period']}\n"
                )

            reply += "\n"

        # 다음 예방접종 일정
        next_date = data.get(
            "next_vaccination_date"
        )

        next_vaccinations = data.get(
            "next_vaccinations", []
        )

        if next_date and next_vaccinations:

            days_until = next_vaccinations[0][
                "days_until"
            ]

            reply += (
                f"📅 다가오는 예방접종 "
                f"(D-{days_until})\n"
                f"- {next_date}\n"
                f"- {next_vaccinations[0]['period']}\n"
            )

            for item in next_vaccinations:

                reply += (
                    f" • {item['name']} "
                    f"{item['dose']}\n"
                )

            reply += "\n"

        else:

            reply += (
                "첫 100일 기준으로 다가오는 "
                "접종 일정이 없어요.\n\n"
            )

        reply += (
            "실제 접종 일정은 이전 접종 이력과 "
            "백신 종류에 따라 달라질 수 있어요. "
            "의료기관에 확인해주세요.\n\n"
        )

        if data.get("calendar_suggestion"):

            reply += (
                "예방접종 일정 확인 알림을 "
                "톡캘린더에 등록해 드릴까요?"
            )

        return make_reply(
            reply,
            [vaccination]
        )

    except Exception as e:

        print(
            "MCP 호출 오류:",
            type(e).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="예방접종 Tool 호출에 실패했습니다."
        )


# ==================================================
# 3. 톡캘린더 등록 대화
# ==================================================

async def handle_calendar(
    request: ChatRequest,
    baby_name: str,
    birth_date: str,
    latest_message: str
) -> dict | None:

    last_assistant = get_last_assistant(
        request
    )

    normalized_message = (
        latest_message.strip().rstrip(".!?")
    )

    calendar_offered = (
        "톡캘린더에 등록해 드릴까요?"
        in last_assistant
    )

    calendar_prepared = (
        "이 일정으로 등록할까요?"
        in last_assistant
    )

    # 일정 등록 대화가 아닌 경우
    if not (
        calendar_offered or calendar_prepared
    ):
        return None

    # STEP 1. 등록 취소
    if normalized_message in NEGATIVE_ANSWERS:

        return make_reply(
            "알겠어요 💗\n"
            "필요할 때 언제든 말씀해주세요."
        )

    # STEP 2. 일정 등록 의사 확인
    if (
        calendar_offered
        and normalized_message in POSITIVE_ANSWERS
    ):

        try:

            vaccination = await call_mcp_tool(
                "get_vaccination_schedule",
                {
                    "baby_name": baby_name,
                    "birth_date": birth_date
                }
            )

            data = vaccination["result"]

            if vaccination["status"] != "success":

                return make_reply(
                    data.get(
                        "message",
                        "예방접종 정보를 확인하지 못했어요."
                    ),
                    [vaccination]
                )

            calendar = data.get(
                "calendar_suggestion"
            )

            if not calendar:

                return make_reply(
                    "현재 등록할 예정 일정이 없어요.",
                    [vaccination]
                )

            event_date = calendar["date"]

            vaccines = data.get(
                "next_vaccinations", []
            )

            vaccine_text = "\n".join(
                f"• {item['name']} {item['dose']}"
                for item in vaccines
            )

            reply = (
                f"{baby_name}의 예방접종 일정을 "
                "준비했어요 💗\n\n"
                "📅 톡캘린더\n"
                f"- 일정명: {baby_name} 예방접종 일정 확인\n"
                f"- 날짜: {event_date}\n"
                "- 시간: 종일\n\n"
                "💉 예방접종 확인 항목\n"
                f"{vaccine_text}\n\n"
                "방문 전 의료기관에 접종 가능 여부를 "
                "확인해주세요.\n\n"
                "이 일정으로 등록할까요?"
            )

            return make_reply(
                reply,
                [vaccination]
            )

        except Exception as e:

            print(
                "MCP 호출 오류:",
                type(e).__name__
            )

            raise HTTPException(
                status_code=500,
                detail="일정 정보 조회에 실패했습니다."
            )

    # STEP 3. 최종 등록 동의
    if (
        calendar_prepared
        and normalized_message in POSITIVE_ANSWERS
    ):

        # 실제 톡캘린더 MCP 호출은 PlayMCP에서 처리
        # return make_reply(
        #     "예방접종 일정 등록 요청을 확인했어요 💗\n\n"
        #     "📅 톡캘린더 등록 요청 준비 완료\n\n"
        #     "현재는 로컬 테스트 환경이에요.\n"
        #     "실제 일정은 아직 등록되지 않았어요.\n"
        #     "PlayMCP에서 등록을 진행할 수 있어요."
        # )

        # 실제 톡캘린더 일정 등록 및 메시지 전송
        registration = await call_mcp_tool(
            "register_vaccination_schedule",
            {
                "baby_name": baby_name,
                "birth_date": birth_date
            }
        )

        result = registration.get("result", {})
        tool_calls = [registration]

        # Local MCP 테스트 환경
        if result.get("status") == "mock":
            return make_reply(
                "예방접종 일정 등록 요청을 확인했어요 💗\n\n"
                "📅 톡캘린더 등록 요청 준비 완료\n\n"
                "로컬 테스트 환경에서는 실제 일정을 등록하지 않아요.",
                tool_calls
            )

         # 일정 등록 실패
        if not result.get("calendar_registered"):
            return make_reply(
                "예방접종 일정을 등록하지 못했어요.\n\n"
                f"{result.get('message', '카카오 MCP 연결 상태를 확인해주세요.')}",
                tool_calls
            )

        # 일정 등록 성공
        reply = (
            "예방접종 일정을 등록했어요 💗\n\n"
            "📅 톡캘린더 일정 등록 완료\n"
        )

  # 리마인드 설정 결과
        if result.get("reminder_registered"):
            reply += "🔔 1일 전 리마인드 설정 완료\n"
        else:
            reply += "🔔 리마인드 설정 확인 필요\n"

        # 카카오톡 메시지 전송 결과
        if result.get("notification_sent"):
            reply += "💬 나와의 채팅방 메시지 전송 완료\n"
        else:
            reply += "💬 완료 메시지를 전송하지 못했어요.\n"

        reply += (
            "\n아기의 첫 100일, 엄마의 새로운 100일.\n"
            "베베모모가 함께할게요."
        )

        return make_reply(reply, tool_calls)
    
    # 다른 질문인 경우 Baby Agent Router로 반환
    return None


# ==================================================
# 4. Baby Agent Router
# ==================================================

async def handle_baby_chat(
    request: ChatRequest
) -> dict:

    user_messages = [
        message.content.strip()
        for message in request.messages
        if message.role == "user"
    ]

    # 아기 소개가 완료되지 않은 경우
    if not is_profile_completed(request):

        return await handle_baby_onboarding(
            request
        )

    if not user_messages:

        return make_reply(
            "어떤 도움이 필요하세요?"
        )

    # 기존 대화에서 아기 정보 확인
    profile = extract_baby_profile(
        request
    )

    if not profile:

        return make_reply(
            "아기의 출생일을 확인하지 못했어요."
        )

    baby_name = profile["baby_name"]
    birth_date = profile["birth_date"]

    # 아기 소개 응답에 포함된 확정 출생일 우선 사용
    for message in request.messages:

        if (
            message.role == "assistant"
            and "함께한" in message.content
            and "생후" in message.content
        ):

            match = re.search(
                r"출생일:\s*(\d{4}-\d{2}-\d{2})",
                message.content
            )

            if match:

                confirmed_date = parse_birth_date(
                    match.group(1)
                )

                if confirmed_date:
                    birth_date = confirmed_date

            break

    latest_message = user_messages[-1]

    # ------------------------------------------
    # 톡캘린더 등록 대화
    # ------------------------------------------

    calendar_reply = await handle_calendar(
        request,
        baby_name,
        birth_date,
        latest_message
    )

    if calendar_reply is not None:

        return calendar_reply

    # ------------------------------------------
    # 예방접종 일정 안내
    # ------------------------------------------

    if any(
        keyword.lower() in latest_message.lower()
        for keyword in VACCINATION_KEYWORDS
    ):

        return await handle_vaccination(
            baby_name,
            birth_date
        )

    # ------------------------------------------
    # 수유 기록 (추후 구현)
    # ------------------------------------------


    # ------------------------------------------
    # 수면 기록 (추후 구현)
    # ------------------------------------------


    # ------------------------------------------
    # 배변 기록 (추후 구현)
    # ------------------------------------------


    # ------------------------------------------
    # 일일 돌봄 리포트 (추후 구현)
    # ------------------------------------------


    # ------------------------------------------
    # 아직 구현하지 않은 질문
    # ------------------------------------------

    return make_reply(
        f"{baby_name}의 돌봄을 함께할게요 💗\n\n"
        "현재 예방접종 일정만 안내해 드릴 수 있어요.\n"
        "예방접종 일정이 궁금하신가요?"
    )
