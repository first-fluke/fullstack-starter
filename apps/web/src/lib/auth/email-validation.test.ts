import axios from "axios";
import { describe, expect, it, vi } from "vitest";

vi.mock("@/lib/api-client", () => ({
  apiClient: {
    post: vi.fn(),
  },
}));

import { apiClient } from "@/lib/api-client";
import { signUpWithEmail } from "@/lib/auth/auth-client";
import { assertSignupEmailSyntax } from "@/lib/auth/email-validation";

describe("assertSignupEmailSyntax", () => {
  it("accepts a normal address and normalizes it", () => {
    expect(assertSignupEmailSyntax("  User@Gmail.COM ")).toBe("user@gmail.com");
  });

  it("does not apply domain policy client-side", () => {
    // Reserved/disposable decisions belong to the API; the client passes
    // the address through and surfaces the API's 400 instead.
    expect(assertSignupEmailSyntax("user@example.com")).toBe("user@example.com");
    expect(assertSignupEmailSyntax("user@mailinator.com")).toBe("user@mailinator.com");
  });

  it("rejects malformed addresses", () => {
    expect(() => assertSignupEmailSyntax("not-an-email")).toThrow(
      "Invalid email address"
    );
    expect(() => assertSignupEmailSyntax("user@")).toThrow("Invalid email address");
    expect(() => assertSignupEmailSyntax("@gmail.com")).toThrow(
      "Invalid email address"
    );
    expect(() => assertSignupEmailSyntax("a@b@c.com")).toThrow(
      "Invalid email address"
    );
  });
});

describe("signUpWithEmail error surfacing", () => {
  it("shows the API's 400 detail to the caller", async () => {
    const apiError = new axios.AxiosError(
      "Request failed with status code 400",
      "ERR_BAD_REQUEST",
      undefined,
      undefined,
      {
        status: 400,
        statusText: "Bad Request",
        headers: {},
        config: {} as never,
        data: { detail: "Disposable email addresses are not allowed" },
      }
    );
    vi.mocked(apiClient.post).mockRejectedValueOnce(apiError);

    await expect(
      signUpWithEmail("user@mailinator.com", "supersecret123", "User")
    ).rejects.toThrow("Disposable email addresses are not allowed");
  });

  it("rethrows non-400 errors unchanged", async () => {
    const networkError = new Error("Network Error");
    vi.mocked(apiClient.post).mockRejectedValueOnce(networkError);

    await expect(
      signUpWithEmail("user@gmail.com", "supersecret123", "User")
    ).rejects.toBe(networkError);
  });
});
