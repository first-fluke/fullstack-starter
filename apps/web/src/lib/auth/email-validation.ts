/**
 * Client-side email checks for the sign-up form.
 *
 * Syntax only. Domain policy (deliverability, disposable and reserved
 * domains) is enforced by the API, which is the authority; its 400
 * message is surfaced to the user by {@link signUpWithEmail}. Keeping no
 * blocklist here keeps it out of the client bundle.
 */
export function assertSignupEmailSyntax(email: string): string {
  const normalized = email.trim().toLowerCase();
  if (!normalized || !normalized.includes("@")) {
    throw new Error("Invalid email address");
  }
  const [localPart, domain] = normalized.split("@");
  if (!localPart || !domain || domain.includes("@")) {
    throw new Error("Invalid email address");
  }
  return normalized;
}

/** @deprecated Use {@link assertSignupEmailSyntax}; kept for call-site compat. */
export const assertSignupEmailAllowed = assertSignupEmailSyntax;
