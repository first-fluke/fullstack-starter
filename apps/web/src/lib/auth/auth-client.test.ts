import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("@/lib/api-client", () => ({ apiClient: { post: vi.fn() } }));
vi.mock("@/lib/auth/token", () => ({ setTokens: vi.fn() }));

import { apiClient } from "@/lib/api-client";
import { registerPasskey, signInWithPasskey } from "@/lib/auth/auth-client";
import { setTokens } from "@/lib/auth/token";

const tokens = { access_token: "access", refresh_token: "refresh" };
const credential = { toJSON: () => ({ id: "credential-id" }) };
const parse = vi.fn((options: object) => ({ ...options, parsed: true }));
const credentials = { create: vi.fn(), get: vi.fn() };

describe("passkeys", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.stubGlobal("PublicKeyCredential", {
      parseCreationOptionsFromJSON: parse,
      parseRequestOptionsFromJSON: parse,
    });
    vi.stubGlobal("navigator", { credentials });
    credentials.create.mockResolvedValue(credential);
    credentials.get.mockResolvedValue(credential);
    vi.mocked(apiClient.post).mockImplementation((url) =>
      Promise.resolve({
        data: url.endsWith("/options")
          ? { ceremony_id: "ceremony", public_key: { challenge: "AQID" } }
          : tokens,
      })
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("registers the credential the browser returns as JSON", async () => {
    await registerPasskey();

    expect(credentials.create).toHaveBeenCalledWith({
      publicKey: { challenge: "AQID", parsed: true },
    });
    expect(apiClient.post).toHaveBeenLastCalledWith("/api/auth/passkeys/register/verify", {
      ceremony_id: "ceremony",
      credential: { id: "credential-id" },
    });
  });

  it("signs in with the credential the browser returns as JSON", async () => {
    await signInWithPasskey("user@example.com");

    expect(credentials.get).toHaveBeenCalledWith({
      publicKey: { challenge: "AQID", parsed: true },
    });
    expect(apiClient.post).toHaveBeenLastCalledWith("/api/auth/passkeys/authenticate/verify", {
      ceremony_id: "ceremony",
      credential: { id: "credential-id" },
    });
    expect(setTokens).toHaveBeenCalledExactlyOnceWith(tokens);
  });

  it("reports browsers without the JSON passkey methods as unsupported", async () => {
    vi.stubGlobal("PublicKeyCredential", {});

    await expect(registerPasskey()).rejects.toThrow("not supported");
    await expect(signInWithPasskey("user@example.com")).rejects.toThrow("not supported");
    expect(apiClient.post).not.toHaveBeenCalled();
  });
});
