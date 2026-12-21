import type { StreamChunk } from "@tanstack/ai";
import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("varlock/env", () => ({
  ENV: { NEXT_PUBLIC_API_URL: "http://api.test/" },
}));

vi.mock("@/lib/auth/token", () => ({
  getAccessToken: vi.fn(),
}));

import { createAiChatConnection, getAiChatUrl } from "@/hooks/use-ai-chat";
import { getAccessToken } from "@/lib/auth/token";

function createSseResponse(events: Array<Record<string, unknown>>): Response {
  const encoder = new TextEncoder();
  const payload = events.map((event) => `data: ${JSON.stringify(event)}\n\n`).join("");
  return new Response(encoder.encode(payload), {
    status: 200,
    headers: { "Content-Type": "text/event-stream" },
  });
}

describe("getAiChatUrl", () => {
  it("normalizes trailing slashes on NEXT_PUBLIC_API_URL", () => {
    expect(getAiChatUrl()).toBe("http://api.test/api/ai/chat");
    expect(getAiChatUrl("https://api.example.com///")).toBe("https://api.example.com/api/ai/chat");
  });
});

describe("createAiChatConnection", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(getAccessToken).mockReturnValue(null);
  });

  it("posts AG-UI RunAgentInput with bearer auth and parses Litestar SSE events", async () => {
    vi.mocked(getAccessToken).mockReturnValue("jwe-access-token");

    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      createSseResponse([
        { type: "RUN_STARTED", threadId: "thread-1", runId: "run-1", timestamp: 1 },
        { type: "TEXT_MESSAGE_START", messageId: "msg-1", role: "assistant", timestamp: 2 },
        { type: "TEXT_MESSAGE_CONTENT", messageId: "msg-1", delta: "Hello ", timestamp: 3 },
        { type: "TEXT_MESSAGE_CONTENT", messageId: "msg-1", delta: "world", timestamp: 4 },
        { type: "TEXT_MESSAGE_END", messageId: "msg-1", timestamp: 5 },
        {
          type: "RUN_FINISHED",
          threadId: "thread-1",
          runId: "run-1",
          timestamp: 6,
          metadata: { tanstack: { finishReason: "stop" } },
        },
      ])
    );

    const connection = createAiChatConnection({ fetchClient: fetchMock });
    const chunks: StreamChunk[] = [];
    for await (const chunk of connection.connect(
      [{ id: "u-1", role: "user", parts: [{ type: "text", content: "Hi" }] }],
      { model: "gemini-2.5-flash" },
      undefined,
      { threadId: "thread-1", runId: "run-1" }
    )) {
      chunks.push(chunk);
    }

    expect(fetchMock).toHaveBeenCalledOnce();
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("http://api.test/api/ai/chat");
    expect(init?.method).toBe("POST");
    expect(init?.headers).toMatchObject({
      "Content-Type": "application/json",
      Authorization: "Bearer jwe-access-token",
    });

    const body = JSON.parse(String(init?.body)) as {
      threadId: string;
      runId: string;
      messages: Array<{ role: string; content: string }>;
      forwardedProps: Record<string, unknown>;
    };
    expect(body.threadId).toBe("thread-1");
    expect(body.runId).toBe("run-1");
    expect(body.messages).toEqual([expect.objectContaining({ role: "user", content: "Hi" })]);
    expect(body.forwardedProps).toMatchObject({ model: "gemini-2.5-flash" });

    expect(chunks.map((chunk) => chunk.type)).toEqual([
      "RUN_STARTED",
      "TEXT_MESSAGE_START",
      "TEXT_MESSAGE_CONTENT",
      "TEXT_MESSAGE_CONTENT",
      "TEXT_MESSAGE_END",
      "RUN_FINISHED",
    ]);
  });

  it("omits Authorization header when no access token is stored", async () => {
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      createSseResponse([
        { type: "RUN_STARTED", threadId: "thread-2", runId: "run-2", timestamp: 1 },
        { type: "RUN_FINISHED", threadId: "thread-2", runId: "run-2", timestamp: 2 },
      ])
    );

    const connection = createAiChatConnection({ fetchClient: fetchMock });
    const chunks: StreamChunk[] = [];
    for await (const chunk of connection.connect(
      [{ id: "u-1", role: "user", parts: [{ type: "text", content: "Ping" }] }],
      undefined,
      undefined,
      { threadId: "thread-2", runId: "run-2" }
    )) {
      chunks.push(chunk);
    }

    expect(fetchMock).toHaveBeenCalledOnce();
    const [, init] = fetchMock.mock.calls[0];
    const headers = init?.headers as Record<string, string>;
    expect(headers.Authorization).toBeUndefined();
    expect(chunks.map((chunk) => chunk.type)).toEqual(["RUN_STARTED", "RUN_FINISHED"]);
  });
});
