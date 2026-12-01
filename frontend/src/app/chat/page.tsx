
"use client";

import Image from "next/image";
import Link from "next/link";
import { useState, useRef, useEffect } from "react";
import {
  Send,
  RotateCcw,
  ChevronRight,
  Terminal,
} from "lucide-react";

type Message = {
  role: "user" | "assistant";
  content: string;
};

const initialMessages: Message[] = [];

const suggestedPrompts = [
  "우리 아기를 소개할게요.",
  "오늘 아기를 위해 무엇을 해주면 좋을까요?",
  "처음 육아를 하는데 도움이 필요해요.",
];

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  "http://localhost:8000";

export default function ChatTestPage() {
  const [messages, setMessages] =
    useState<Message[]>(initialMessages);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [debug, setDebug] = useState<unknown[]>([]);
  const [showDebug, setShowDebug] = useState(false);
  const [error, setError] = useState("");

  const mainRef = useRef<HTMLElement>(null);
  const chatAreaRef = useRef<HTMLElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // 최신 메시지 자동 스크롤
  // scrollIntoView는 window까지 스크롤시켜 모바일에서 헤더가 밀려 올라가므로
  // 채팅 영역 내부만 스크롤한다.
  useEffect(() => {
    const area = chatAreaRef.current;
    if (!area) return;

    area.scrollTo({
      top: area.scrollHeight,
      behavior: "smooth",
    });
  }, [messages, loading]);

  // 모바일 키보드 대응
  // iOS Safari는 키보드가 올라와도 레이아웃 높이를 줄이지 않고 페이지를 밀어 올린다.
  // 실제로 보이는 영역(visualViewport)에 채팅 화면의 높이·위치를 맞춰 헤더를 고정한다.
  useEffect(() => {
    const vv = window.visualViewport;
    const main = mainRef.current;
    if (!vv || !main) return;

    const sync = () => {
      main.style.height = `${vv.height}px`;
      main.style.transform = `translateY(${vv.offsetTop}px)`;
    };

    sync();
    vv.addEventListener("resize", sync);
    vv.addEventListener("scroll", sync);

    return () => {
      vv.removeEventListener("resize", sync);
      vv.removeEventListener("scroll", sync);
    };
  }, []);

  // 키보드가 올라오는 등 채팅 영역 높이가 바뀌어도 최신 메시지가 보이도록 유지
  // 높이가 줄어도 scrollTop은 그대로라 하단 메시지가 잘리므로,
  // 사용자가 맨 아래를 보고 있었다면 다시 맨 아래로 맞춘다.
  useEffect(() => {
    const area = chatAreaRef.current;
    if (!area) return;

    const BOTTOM_THRESHOLD = 80;
    let stickToBottom = true;

    const onScroll = () => {
      stickToBottom =
        area.scrollHeight - area.scrollTop - area.clientHeight <
        BOTTOM_THRESHOLD;
    };

    const observer = new ResizeObserver(() => {
      if (stickToBottom) {
        area.scrollTop = area.scrollHeight;
      }
    });

    area.addEventListener("scroll", onScroll, { passive: true });
    observer.observe(area);

    return () => {
      area.removeEventListener("scroll", onScroll);
      observer.disconnect();
    };
  }, []);

  // 메시지 전송
  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const nextMessages: Message[] = [
      ...messages,
      {
        role: "user",
        content: input.trim(),
      },
    ];

    setMessages(nextMessages);
    setInput("");
    setError("");
    setLoading(true);

    try {
      const response = await fetch(
        `${API_URL}/api/chat`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            messages: nextMessages,
          }),
        }
      );

      if (!response.ok) {
        throw new Error(
          `API 요청 실패: ${response.status}`
        );
      }

      const data = await response.json();

      if (typeof data.reply !== "string") {
        throw new Error("응답 형식이 올바르지 않습니다.");
      }

      setMessages([
        ...nextMessages,
        {
          role: "assistant",
          content: data.reply,
        },
      ]);

      setDebug((prev) => [
        ...prev,
        ...(Array.isArray(data.tool_calls)
          ? data.tool_calls
          : []),
      ]);
    } catch (err) {
      console.error(err);

      setError(
        "채팅 서버에 연결하지 못했어요. Backend 서버 상태를 확인해주세요."
      );
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  // 대화 초기화
  const resetChat = () => {
    setMessages([]);
    setDebug([]);
    setInput("");
    setError("");
    inputRef.current?.focus();
  };

  // 추천 질문 선택
  const selectPrompt = (prompt: string) => {
    setInput(prompt);
    inputRef.current?.focus();
  };

  return (
    <main
      ref={mainRef}
      className="fixed inset-x-0 top-0 h-dvh overflow-hidden text-[#624B3D]"
    >
      <div className="mx-auto flex h-full max-w-2xl flex-col min-[720px]:border min-[720px]:border-black/10">

         <header className="flex shrink-0 items-center gap-3 border-b border-[#E9D8C8] px-5 py-3">

          <Link
            href="/"
            aria-label="BebeMomo 홈으로 이동"
            className="flex min-w-0 flex-1 items-center gap-3 rounded-xl "
          >
            <Image
              src="/logo.png"
              alt="BebeMomo"
              width={44}
              height={44}
              className="h-11 w-11 shrink-0 rounded-full object-contain"
              priority
            />

            <div className="min-w-0">
              <h1 className="text-base font-bold">
                <span className="text-[#398DBD]">Bebe</span>
                <span className="text-[#E47E67]">Momo</span>
              </h1>

              <p className="mt-0.5 text-xs text-[#806B5C]">
                엄마와 아기 곁을 지키는 AI Care
              </p>
            </div>
          </Link>

          <button
            type="button"
            onClick={resetChat}
            disabled={loading}
            title="대화 초기화"
            aria-label="대화 초기화"
            className="rounded-full p-2 text-[#A58570] transition-colors hover:bg-[#E9D8C8] disabled:opacity-40"
          >
            <RotateCcw size={19} />
          </button>

        </header>

        {/* =========================
            Chat Area
        ========================= */}
        <section
          ref={chatAreaRef}
          className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-5 py-5"
        >

          {/* 초기 화면 */}
          {messages.length === 0 && (
            <div className="flex min-h-full flex-col items-center justify-center gap-5 py-8">

              <Image
                src="/logo.png"
                alt="BebeMomo"
                width={96}
                height={96}
                className="h-24 w-24 rounded-full object-contain"
                priority
              />

              <div className="space-y-3 text-center">

                <h2 className="text-xl font-bold leading-relaxed">
                  엄마도 아기도 처음이니까
                  <br />
                  베베와 모모가 늘 곁에 있을게요
                </h2>

              </div>

              <div className="mt-4 w-full max-w-md space-y-3">

                <p className="mb-4 text-center text-sm font-medium text-[#806B5C]">
                  오늘은 어떤 도움이 필요하세요?
                </p>

                {suggestedPrompts.map((prompt) => (
                  <button
                    key={prompt}
                    type="button"
                    onClick={() => selectPrompt(prompt)}
                    className="flex w-full items-center justify-between gap-3 rounded-2xl border border-[#E9D8C8] bg-white px-4 py-3 text-left text-sm transition-colors hover:bg-[#E9D8C8]"
                  >
                    <span>{prompt}</span>

                    <ChevronRight
                      size={16}
                      className="shrink-0 text-[#A58570]"
                    />
                  </button>
                ))}

              </div>
            </div>
          )}

          {/* 채팅 메시지 */}
          <div className="space-y-4">

            {messages.map((message, index) => (
              <div
                key={index}
                className={`flex items-start gap-2 ${
                  message.role === "user"
                    ? "justify-end"
                    : "justify-start"
                }`}
              >

                {/* AI 프로필 이미지 */}
                {message.role === "assistant" && (
                  <Image
                    src="/logo.png"
                    alt="BebeMomo"
                    width={32}
                    height={32}
                    className="mt-1 h-8 w-8 shrink-0 rounded-full object-contain"
                  />
                )}

                {/* 메시지 말풍선 */}
                <div
                  className={`max-w-[82%] whitespace-pre-wrap break-words rounded-2xl px-4 py-2 text-[13px] leading-relaxed font-medium ${
                    message.role === "user"
                      ? "rounded-tr-sm bg-[#E9D8C8] text-[#624B3D]"
                      : "rounded-tl-sm border border-[#E9D8C8] bg-white text-[#624B3D]"
                  }`}
                >
                  {message.content}
                </div>

              </div>
            ))}

            {/* AI 응답 로딩 */}
            {loading && (
              <div className="flex items-start gap-2">

                <Image
                  src="/logo.png"
                  alt="BebeMomo"
                  width={32}
                  height={32}
                  className="mt-1 h-8 w-8 shrink-0 rounded-full object-contain"
                />

                <div className="rounded-2xl rounded-tl-sm border border-[#E9D8C8] bg-white px-4 py-4">

                  <div className="flex items-center gap-1.5">

                    <span className="h-2 w-2 animate-bounce rounded-full bg-[#A58570]" />

                    <span className="h-2 w-2 animate-bounce rounded-full bg-[#A58570] [animation-delay:150ms]" />

                    <span className="h-2 w-2 animate-bounce rounded-full bg-[#A58570] [animation-delay:300ms]" />

                  </div>

                  <p className="mt-3 text-xs text-[#806B5C]">
                    베베모모가 답변을 준비하고 있어요.
                  </p>

                </div>
              </div>
            )}

            {/* 오류 메시지 */}
            {error && (
              <div
                role="alert"
                className="rounded-xl border border-[#E8C7C2] bg-[#FFF1EF] px-4 py-3 text-xs leading-relaxed text-[#A65D53]"
              >
                {error}
              </div>
            )}

          </div>

        </section>

        {/* =========================
            MCP Debug Console
        ========================= */}
        {showDebug && (
          <div className="shrink-0 border-t border-[#E9D8C8] bg-white p-4">

            <div className="mb-3 flex items-center justify-between">

              <div className="flex items-center gap-2 text-xs font-semibold">
                <Terminal size={15} />
                MCP Debug Console
              </div>

              <span className="text-xs text-[#806B5C]">
                {debug.length} Tool Calls
              </span>

            </div>

            <pre className="max-h-40 overflow-auto rounded-xl bg-[#F9F3EB] p-3 text-xs leading-relaxed text-[#624B3D]">
              {debug.length > 0
                ? JSON.stringify(debug, null, 2)
                : "아직 호출된 MCP Tool이 없습니다."}
            </pre>

          </div>
        )}

        {/* =========================
            Chat Input
        ========================= */}
        <footer className="shrink-0 border-t border-[#E9D8C8] px-4 py-3">

          <form
            className="flex items-center gap-2 rounded-2xl border border-[#E9D8C8] bg-white p-2"
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
          >

            <input
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="베베모모에게 이야기해 주세요."
              aria-label="채팅 메시지"
              autoComplete="off"
              className="min-w-0 flex-1 bg-white px-3 text-sm text-[#624B3D] outline-none placeholder:text-[#A58570]"
            />

            <button
              type="submit"
              disabled={loading || !input.trim()}
              aria-label="메시지 전송"
              className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-[#A58570] text-white transition-colors hover:bg-[#94745F] disabled:opacity-40"
            >
              <Send size={18} />
            </button>

          </form>

          <div className="mt-3 flex items-center justify-between px-1 text-[11px] text-[#806B5C]">

            <span>BebeMomo · Agent Test</span>

            <button
              type="button"
              onClick={() => setShowDebug(!showDebug)}
              className="flex items-center gap-1 transition-colors hover:text-[#624B3D]"
            >
              <Terminal size={13} />

              {showDebug
                ? "Hide Debug"
                : "MCP Debug"}
            </button>

          </div>

        </footer>

      </div>
    </main>
  );
}
