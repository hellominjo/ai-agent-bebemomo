
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.schemas import ChatRequest
from api.agents.baby_agent import handle_baby_chat


app = FastAPI(
    title="BebeMomo Chat API",
    version="1.0.0"
)


# ==================================================
# CORS 설정
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==================================================
# Agent Router
# ==================================================

AGENT_HANDLERS = {
    "baby": handle_baby_chat
}


# ==================================================
# Health Check
# ==================================================

@app.get("/")
def health_check():
    return {
        "status": "running",
        "service": "BebeMomo Chat API"
    }


# ==================================================
# Chat API
# ==================================================

@app.post("/api/chat")
async def chat(request: ChatRequest):

    handler = AGENT_HANDLERS.get(request.agent)

    if not handler:
        return {
            "reply": "현재 준비 중인 Agent예요.",
            "tool_calls": []
        }

    return await handler(request)
