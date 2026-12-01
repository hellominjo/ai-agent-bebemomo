
# BebeMomo – AI Baby & Mom Care Agent

> 엄마도 아기도 처음이니까
> 아기를 돌보는 엄마, 그 엄마를 돌보는 AI. Every first moment, together.

## Overview

BebeMomo(베베모모)는 신생아의 건강과 성장, 산모의 신체적·정서적 건강을 함께 돌보는 AI Care Agent입니다. 카카오 MCP를 활용하여 맞춤형 육아 정보, 산모 마음 케어, 의료기관 검색, 건강관리 일정 및 가족 돌봄을 지원합니다.

## Key Features

- **Baby Care**: 성장 단계별 맞춤형 신생아 케어 가이드
- **Mom Care**: 산모의 정서적 건강 및 산후 회복 지원
- **Family Care**: 가족 돌봄 계획 및 역할 추천
- **Medical Connect**: 의료기관 및 전문 상담기관 검색
- **Health Schedule**: 예방접종 및 건강검진 일정 관리
- **AI Care Agent**: RAG 기반 맞춤형 건강정보 제공

## Kakao MCP Integration

| Service | Description |
|---|---|
| KakaoTalk | 일상 케어 메시지 및 돌봄 정보 전달 |
| Kakao Map | 의료기관 및 상담기관 검색 |
| Kakao Calendar | 건강검진 및 돌봄 일정 관리 |
| Melon | 산모의 휴식을 위한 음악 추천 (예정) |

## Tech Stack

- Frontend: Next.js, TypeScript, Tailwind CSS
- Backend: Python, FastAPI
- AI Agent: LangGraph, OpenAI
- MCP: FastMCP, Kakao PlayMCP
- Database: Supabase, PostgreSQL, pgvector
- Deployment: Vercel, Google Cloud Run

## Project Structure

```text
ai-agnet-bebemomo/
├── frontend/       # Web application
├── backend/        # AI Agent & MCP Server
├── data/           # RAG knowledge base
├── tests/          # Agent & MCP tests
└── README.md
```

## Project Status

🚧 Under Development

## Disclaimer

본 서비스는 의료적 진단이나 처방을 대체하지 않으며,
건강정보 제공 및 의료기관 연결을 목적으로 합니다.

## About

Developed for the Kakao MCP Agent Competition.

