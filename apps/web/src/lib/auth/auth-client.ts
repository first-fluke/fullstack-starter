"use client";

import axios from "axios";
import { useEffect, useState } from "react";
import { ENV } from "varlock/env";

import type { UserResponse } from "@/lib/api/model";
import { apiClient } from "@/lib/api-client";
import { assertSignupEmailSyntax } from "@/lib/auth/email-validation";
import {
  AUTH_STATE_CHANGE_EVENT,
  type AuthTokens,
  clearTokens,
  getRefreshToken,
  hasTokens,
  setTokens,
} from "@/lib/auth/token";

export type OAuthProviderId = "google" | "github" | "facebook";

interface BackendSession {
  user: UserResponse;
}

interface PasskeyOptions<T> {
  ceremony_id: string;
  public_key: T;
}

export async function signUpWithEmail(email: string, password: string, name: string) {
  const normalizedEmail = assertSignupEmailSyntax(email);
  try {
    const { data } = await apiClient.post<AuthTokens>("/api/auth/register", {
      email: normalizedEmail,
      password,
      name,
    });
    setTokens(data);
    return data;
  } catch (error) {
    // Surface the API's 400 detail (e.g. disposable/reserved domain,
    // undeliverable domain) so the form can show it verbatim.
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      if (typeof detail === "string" && detail) {
        throw new Error(detail);
      }
    }
    throw error;
  }
}

export async function signInWithEmail(email: string, password: string) {
  const { data } = await apiClient.post<AuthTokens>("/api/auth/login", { email, password });
  setTokens(data);
  return data;
}

export function startOAuthSignIn(
  provider: OAuthProviderId,
  callbackPath: string,
  returnTo = "/"
): void {
  const redirectUri = new URL(callbackPath, window.location.origin).toString();
  const url = new URL(`/api/auth/oauth/${provider}/authorize`, ENV.NEXT_PUBLIC_API_URL);
  url.searchParams.set("redirect_uri", redirectUri);
  url.searchParams.set("return_to", returnTo);
  window.location.assign(url);
}

export async function exchangeOAuthCode(code: string): Promise<AuthTokens> {
  const { data } = await apiClient.post<AuthTokens>("/api/auth/oauth/exchange", { code });
  setTokens(data);
  return data;
}

export async function registerPasskey(): Promise<void> {
  if (!window.PublicKeyCredential?.parseCreationOptionsFromJSON)
    throw new Error("Passkeys are not supported by this browser");
  const { data } = await apiClient.post<PasskeyOptions<PublicKeyCredentialCreationOptionsJSON>>(
    "/api/auth/passkeys/register/options"
  );
  const credential = (await navigator.credentials.create({
    publicKey: PublicKeyCredential.parseCreationOptionsFromJSON(data.public_key),
  })) as PublicKeyCredential | null;
  if (!credential) throw new Error("Passkey registration was cancelled");
  await apiClient.post("/api/auth/passkeys/register/verify", {
    ceremony_id: data.ceremony_id,
    credential: credential.toJSON(),
  });
}

export async function signInWithPasskey(email: string): Promise<AuthTokens> {
  if (!window.PublicKeyCredential?.parseRequestOptionsFromJSON)
    throw new Error("Passkeys are not supported by this browser");
  const { data } = await apiClient.post<PasskeyOptions<PublicKeyCredentialRequestOptionsJSON>>(
    "/api/auth/passkeys/authenticate/options",
    { email }
  );
  const credential = (await navigator.credentials.get({
    publicKey: PublicKeyCredential.parseRequestOptionsFromJSON(data.public_key),
  })) as PublicKeyCredential | null;
  if (!credential) throw new Error("Passkey authentication was cancelled");
  const response = await apiClient.post<AuthTokens>("/api/auth/passkeys/authenticate/verify", {
    ceremony_id: data.ceremony_id,
    credential: credential.toJSON(),
  });
  setTokens(response.data);
  return response.data;
}

async function loadBackendSession(): Promise<BackendSession | null> {
  if (!hasTokens()) return null;
  try {
    const { data } = await apiClient.get<UserResponse>("/api/auth/me");
    return { user: data };
  } catch {
    clearTokens();
    return null;
  }
}

export function useSession() {
  const [data, setData] = useState<BackendSession | null>(null);
  const [isPending, setIsPending] = useState(true);

  useEffect(() => {
    let cancelled = false;
    const syncSession = async () => {
      const session = await loadBackendSession();
      if (!cancelled) {
        setData(session);
        setIsPending(false);
      }
    };
    void syncSession();
    const handleAuthStateChange = () => void syncSession();
    window.addEventListener(AUTH_STATE_CHANGE_EVENT, handleAuthStateChange);
    window.addEventListener("storage", handleAuthStateChange);
    return () => {
      cancelled = true;
      window.removeEventListener(AUTH_STATE_CHANGE_EVENT, handleAuthStateChange);
      window.removeEventListener("storage", handleAuthStateChange);
    };
  }, []);

  return { data, isPending };
}

export async function signOut(): Promise<void> {
  const refreshToken = getRefreshToken();
  try {
    if (refreshToken) {
      await apiClient.post("/api/auth/logout", { refresh_token: refreshToken });
    }
  } catch {
    // Local logout must still complete if server-side revocation is unavailable.
  } finally {
    clearTokens();
  }
}
