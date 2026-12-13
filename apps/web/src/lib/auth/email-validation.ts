import { DISPOSABLE_EMAIL_DOMAINS } from "@/lib/auth/disposable-email-domains";

const RESERVED_DOMAINS = new Set([
  "example.com",
  "example.net",
  "example.org",
  "example.jp",
  "example",
  "test",
  "invalid",
  "localhost",
]);

const RESERVED_SUFFIXES = [".test", ".invalid", ".localhost", ".example"];

const TRAILING_DOT = /\.$/;

function domainOf(email: string): string {
  const parts = email.split("@");
  return parts[parts.length - 1]?.trim().toLowerCase().replace(TRAILING_DOT, "") ?? "";
}

export function isReservedEmailDomain(domain: string): boolean {
  return (
    RESERVED_DOMAINS.has(domain) ||
    RESERVED_SUFFIXES.some((suffix) => domain.endsWith(suffix))
  );
}

export function isDisposableEmailDomain(domain: string): boolean {
  if (DISPOSABLE_EMAIL_DOMAINS.has(domain)) return true;
  const parts = domain.split(".");
  for (let i = 0; i < parts.length - 1; i++) {
    if (DISPOSABLE_EMAIL_DOMAINS.has(parts.slice(i).join("."))) return true;
  }
  return false;
}

export function assertSignupEmailAllowed(email: string): string {
  const normalized = email.trim().toLowerCase();
  if (!normalized || !normalized.includes("@")) {
    throw new Error("Invalid email address");
  }
  const domain = domainOf(normalized);
  if (isReservedEmailDomain(domain)) {
    throw new Error("Email domain is not allowed");
  }
  if (isDisposableEmailDomain(domain)) {
    throw new Error("Disposable email addresses are not allowed");
  }
  return normalized;
}
