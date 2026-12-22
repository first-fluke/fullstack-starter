import axios, {
  type AxiosAdapter,
  AxiosError,
  AxiosHeaders,
  type AxiosRequestConfig,
  type AxiosResponse,
  type InternalAxiosRequestConfig,
} from "axios";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("varlock/env", () => ({
  ENV: { NEXT_PUBLIC_API_URL: "http://api.test" },
}));

vi.mock("@/lib/auth/token", () => ({
  clearTokens: vi.fn(),
  getAccessToken: vi.fn(),
  getRefreshToken: vi.fn(),
  setTokens: vi.fn(),
}));

import { apiClient } from "@/lib/api-client";
import { clearTokens, getAccessToken, getRefreshToken, setTokens } from "@/lib/auth/token";

const refreshedTokens = { access_token: "new-access", refresh_token: "new-refresh" };

const refreshResponse: AxiosResponse = {
  data: refreshedTokens,
  status: 200,
  statusText: "OK",
  headers: {},
  config: { headers: new AxiosHeaders() },
};

const adapter = vi.fn<AxiosAdapter>();

// "<url> <Authorization>" captured when each request is sent.
const sentRequests: string[] = [];

function respond(config: InternalAxiosRequestConfig, status: number): Promise<AxiosResponse> {
  sentRequests.push(`${config.url} ${config.headers.Authorization ?? "anonymous"}`);
  const response: AxiosResponse = {
    data: { url: config.url },
    status,
    statusText: String(status),
    headers: {},
    config,
  };
  if (status >= 400) {
    return Promise.reject(
      new AxiosError(
        `Request failed with status code ${status}`,
        AxiosError.ERR_BAD_REQUEST,
        config,
        null,
        response
      )
    );
  }
  return Promise.resolve(response);
}

// Requests without an Authorization header get 401; retried requests carry one and succeed.
function respondUnauthorizedUntilBearer(config: InternalAxiosRequestConfig) {
  return respond(config, config.headers.Authorization ? 200 : 401);
}

describe("apiClient response interceptor", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    sentRequests.length = 0;
    vi.mocked(getAccessToken).mockReturnValue(null);
    vi.mocked(getRefreshToken).mockReturnValue("stored-refresh");
    vi.mocked(setTokens).mockImplementation((tokens) => {
      vi.mocked(getAccessToken).mockReturnValue(tokens.access_token);
      vi.mocked(getRefreshToken).mockReturnValue(tokens.refresh_token);
    });
    vi.spyOn(axios, "post").mockResolvedValue(refreshResponse);
    adapter.mockImplementation(respondUnauthorizedUntilBearer);
    apiClient.defaults.adapter = adapter;
    vi.stubGlobal("location", { href: "http://localhost:3000/dashboard" });
  });

  afterEach(() => {
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });

  it("rejects non-401 errors without refreshing", async () => {
    adapter.mockImplementation((config) => respond(config, 500));

    await expect(apiClient.get("/items")).rejects.toMatchObject({ response: { status: 500 } });

    expect(getRefreshToken).not.toHaveBeenCalled();
    expect(axios.post).not.toHaveBeenCalled();
    expect(clearTokens).not.toHaveBeenCalled();
  });

  it("rejects a 401 for a request already marked as retried", async () => {
    const config: AxiosRequestConfig & { _retry: boolean } = { _retry: true };

    await expect(apiClient.get("/items", config)).rejects.toMatchObject({
      response: { status: 401 },
    });

    expect(getRefreshToken).not.toHaveBeenCalled();
    expect(axios.post).not.toHaveBeenCalled();
  });

  it("clears tokens and stays on the page when no refresh token is stored", async () => {
    vi.mocked(getRefreshToken).mockReturnValue(null);

    await expect(apiClient.get("/items")).rejects.toMatchObject({ response: { status: 401 } });

    expect(clearTokens).toHaveBeenCalledOnce();
    expect(window.location.href).toBe("http://localhost:3000/dashboard");
    expect(axios.post).not.toHaveBeenCalled();
  });

  it("refreshes the access token and retries the original request", async () => {
    const response = await apiClient.get("/items");

    expect(response.status).toBe(200);
    expect(axios.post).toHaveBeenCalledExactlyOnceWith(
      `${apiClient.defaults.baseURL}/api/auth/refresh`,
      { refresh_token: "stored-refresh" }
    );
    expect(setTokens).toHaveBeenCalledExactlyOnceWith(refreshedTokens);
    expect(sentRequests).toEqual(["/items anonymous", "/items Bearer new-access"]);
    expect(clearTokens).not.toHaveBeenCalled();
  });

  it("clears tokens and stays on the page when the refresh request fails", async () => {
    const refreshError = new Error("refresh failed");
    vi.mocked(axios.post).mockRejectedValue(refreshError);

    await expect(apiClient.get("/items")).rejects.toBe(refreshError);

    expect(clearTokens).toHaveBeenCalledOnce();
    expect(window.location.href).toBe("http://localhost:3000/dashboard");
    expect(setTokens).not.toHaveBeenCalled();
    expect(adapter).toHaveBeenCalledOnce();
  });

  it("retries requests queued during an in-flight refresh with the new token", async () => {
    let resolveRefresh: (response: AxiosResponse) => void = () => undefined;
    vi.mocked(axios.post).mockReturnValue(
      new Promise<AxiosResponse>((resolve) => {
        resolveRefresh = resolve;
      })
    );

    const first = apiClient.get("/first");
    await vi.waitFor(() => expect(axios.post).toHaveBeenCalledOnce());
    const second = apiClient.get("/second");
    await vi.waitFor(() => expect(getRefreshToken).toHaveBeenCalledTimes(2));

    resolveRefresh(refreshResponse);
    const responses = await Promise.all([first, second]);

    expect(responses.map((response) => response.status)).toEqual([200, 200]);
    expect(axios.post).toHaveBeenCalledOnce();
    expect(sentRequests.slice(0, 2)).toEqual(["/first anonymous", "/second anonymous"]);
    expect(sentRequests.slice(2).sort()).toEqual([
      "/first Bearer new-access",
      "/second Bearer new-access",
    ]);
  });

  it("retries only once when the request still gets a 401 after the refresh", async () => {
    adapter.mockImplementation((config) => respond(config, 401));

    await expect(apiClient.get("/items")).rejects.toMatchObject({ response: { status: 401 } });

    expect(axios.post).toHaveBeenCalledOnce();
    expect(sentRequests).toEqual(["/items anonymous", "/items Bearer new-access"]);
  });

  it("rejects every waiting request when the shared refresh fails", async () => {
    const refreshError = new Error("refresh failed");
    let rejectRefresh: (error: Error) => void = () => undefined;
    vi.mocked(axios.post).mockReturnValue(
      new Promise<AxiosResponse>((_resolve, reject) => {
        rejectRefresh = reject;
      })
    );

    const settled = Promise.allSettled([apiClient.get("/first"), apiClient.get("/second")]);
    await vi.waitFor(() => expect(getRefreshToken).toHaveBeenCalledTimes(2));
    rejectRefresh(refreshError);

    expect(await settled).toEqual([
      { status: "rejected", reason: refreshError },
      { status: "rejected", reason: refreshError },
    ]);
    expect(axios.post).toHaveBeenCalledOnce();
    expect(clearTokens).toHaveBeenCalledOnce();
  });

  it("starts a new refresh after an earlier one failed", async () => {
    vi.mocked(axios.post).mockRejectedValueOnce(new Error("refresh failed"));
    await expect(apiClient.get("/items")).rejects.toThrow("refresh failed");

    const response = await apiClient.get("/items");

    expect(response.status).toBe(200);
    expect(axios.post).toHaveBeenCalledTimes(2);
  });

  it("does not store refreshed tokens after the user signed out", async () => {
    vi.mocked(axios.post).mockImplementation(() => {
      vi.mocked(getRefreshToken).mockReturnValue(null);
      return Promise.resolve(refreshResponse);
    });

    await expect(apiClient.get("/items")).rejects.toMatchObject({ response: { status: 401 } });

    expect(setTokens).not.toHaveBeenCalled();
  });
});
