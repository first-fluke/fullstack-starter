"use client";

import {
  createChatHook,
  type FetchConnectionOptions,
  fetchServerSentEvents,
} from "@tanstack/ai-react";
import { ENV } from "varlock/env";
import { getAccessToken } from "@/lib/auth/token";

export const AI_CHAT_PATH = "/api/ai/chat";

const TRAILING_SLASHES_RE = /\/+$/;

function normalizeHeaders(headers?: Record<string, string> | Headers): Record<string, string> {
  if (!headers) {
    return {};
  }
  if (headers instanceof Headers) {
    return Object.fromEntries(headers.entries());
  }
  return headers;
}

/**
 * Resolve the Litestar AG-UI SSE chat endpoint URL from `NEXT_PUBLIC_API_URL`.
 */
export function getAiChatUrl(apiUrl: string = ENV.NEXT_PUBLIC_API_URL): string {
  return `${apiUrl.replace(TRAILING_SLASHES_RE, "")}${AI_CHAT_PATH}`;
}

/**
 * Build a TanStack AI SSE connection adapter targeting the Litestar API and
 * attaching the current JWE access token when present.
 */
export function createAiChatConnection(overrides: FetchConnectionOptions = {}) {
  return fetchServerSentEvents(getAiChatUrl, () => {
    const token = getAccessToken();
    const baseHeaders = normalizeHeaders(overrides.headers);

    return {
      ...overrides,
      headers: token ? { ...baseHeaders, Authorization: `Bearer ${token}` } : baseHeaders,
    };
  });
}

/**
 * Application chat hook pre-bound to the Litestar AG-UI SSE endpoint.
 * @see https://tanstack.com/ai/latest
 *
 * @example
 * ```tsx
 * const { messages, sendMessage, isLoading, stop } = useAppChat({
 *   threadId: "assistant",
 * });
 * ```
 */
export const { useChat: useAppChat } = createChatHook({
  connection: createAiChatConnection(),
});
