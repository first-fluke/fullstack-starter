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
  const parts = normalized.split("@");
  if (parts.length !== 2 || !parts[0] || !parts[1]) {
    throw new Error("Invalid email address");
  }
  return normalized;
}

/** @deprecated Use {@link assertSignupEmailSyntax}; kept for call-site compat. */
export const assertSignupEmailAllowed = assertSignupEmailSyntax;
