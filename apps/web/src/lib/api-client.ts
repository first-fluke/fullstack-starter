import axios, { type InternalAxiosRequestConfig } from "axios";
import { ENV } from "varlock/env";
import { clearTokens, getAccessToken, getRefreshToken, setTokens } from "@/lib/auth/token";

export const apiClient = axios.create({
  baseURL: ENV.NEXT_PUBLIC_API_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
});

type RetryableRequest = InternalAxiosRequestConfig & { _retry?: boolean };

let refreshing: Promise<void> | undefined;

async function refreshTokens(refreshToken: string): Promise<void> {
  try {
    const { data } = await axios.post(`${ENV.NEXT_PUBLIC_API_URL}/api/auth/refresh`, {
      refresh_token: refreshToken,
    });
    // Do not sign the user back in if they signed out in the meantime.
    if (getRefreshToken() === refreshToken) setTokens(data);
  } catch (error) {
    clearTokens(); // useSession() listens for this and reports the signed-out state.
    throw error;
  }
}

apiClient.interceptors.request.use((config) => {
  const token = getAccessToken();
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(undefined, async (error) => {
  const request: RetryableRequest | undefined = error.config;
  if (error.response?.status !== 401 || !request || request._retry) throw error;

  const refreshToken = getRefreshToken();
  if (!refreshToken) {
    clearTokens();
    throw error;
  }

  request._retry = true;
  // Requests that fail together share one refresh.
  refreshing ??= refreshTokens(refreshToken).finally(() => {
    refreshing = undefined;
  });
  await refreshing;
  return apiClient(request);
});
