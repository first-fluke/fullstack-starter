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

let isRefreshing = false;
let refreshSubscribers: ((token: string) => void)[] = [];

function subscribeTokenRefresh(cb: (token: string) => void) {
  refreshSubscribers.push(cb);
}

function onRefreshed(token: string) {
  refreshSubscribers.forEach((cb: (token: string) => void) => {
    cb(token);
  });
  refreshSubscribers = [];
}

function setBearerToken(request: RetryableRequest, token: string) {
  if (request.headers) {
    request.headers.Authorization = `Bearer ${token}`;
  }
}

function clearTokensAndRedirectToLogin() {
  clearTokens();
  if (typeof window !== "undefined") {
    window.location.href = "/login";
  }
}

function retryAfterRefresh(originalRequest: RetryableRequest) {
  return new Promise((resolve) => {
    subscribeTokenRefresh((token: string) => {
      setBearerToken(originalRequest, token);
      resolve(apiClient(originalRequest));
    });
  });
}

async function refreshAndRetry(originalRequest: RetryableRequest, refreshToken: string) {
  isRefreshing = true;

  try {
    const response = await axios.post(`${ENV.NEXT_PUBLIC_API_URL}/api/auth/refresh`, {
      refresh_token: refreshToken,
    });

    const newAccessToken = response.data.access_token;
    setTokens(response.data);
    onRefreshed(newAccessToken);
    isRefreshing = false;

    setBearerToken(originalRequest, newAccessToken);

    return apiClient(originalRequest);
  } catch (refreshError) {
    isRefreshing = false;
    clearTokensAndRedirectToLogin();
    return Promise.reject(refreshError);
  }
}

apiClient.interceptors.request.use((config) => {
  const token = getAccessToken();
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest: RetryableRequest | undefined = error.config;

    if (error.response?.status !== 401 || !originalRequest || originalRequest._retry) {
      return Promise.reject(error);
    }

    const refreshToken = getRefreshToken();

    if (!refreshToken) {
      clearTokensAndRedirectToLogin();
      return Promise.reject(error);
    }

    if (isRefreshing) {
      return retryAfterRefresh(originalRequest);
    }

    return refreshAndRetry(originalRequest, refreshToken);
  }
);
