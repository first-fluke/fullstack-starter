import { describe, expect, it } from "vitest";

import { assertSignupEmailAllowed } from "@/lib/auth/email-validation";

describe("assertSignupEmailAllowed", () => {
  it("accepts a normal address and normalizes it", () => {
    expect(assertSignupEmailAllowed("  User@Gmail.COM ")).toBe("user@gmail.com");
  });

  it("rejects reserved domains", () => {
    expect(() => assertSignupEmailAllowed("user@example.com")).toThrow(
      "Email domain is not allowed"
    );
    expect(() => assertSignupEmailAllowed("user@mail.example.test")).toThrow(
      "Email domain is not allowed"
    );
    expect(() => assertSignupEmailAllowed("user@localhost")).toThrow(
      "Email domain is not allowed"
    );
  });

  it("rejects disposable domains and subdomains", () => {
    expect(() => assertSignupEmailAllowed("user@mailinator.com")).toThrow(
      "Disposable email addresses are not allowed"
    );
    expect(() => assertSignupEmailAllowed("user@sub.mailinator.com")).toThrow(
      "Disposable email addresses are not allowed"
    );
  });

  it("rejects malformed addresses", () => {
    expect(() => assertSignupEmailAllowed("not-an-email")).toThrow(
      "Invalid email address"
    );
  });
});
