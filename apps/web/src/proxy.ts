import createMiddleware from "next-intl/middleware";
import { routing } from "@/lib/i18n/routing";

export default createMiddleware(routing);

export const config = {
  matcher: [
    // Match all pathnames except for:
    // - api routes
    // - _next (Next.js internals)
    // - _vercel (Vercel internals)
    // - .well-known (native app association files)
    // - static files (images, fonts, etc.)
    "/((?!api|_next|_vercel|\\.well-known|.*\\..*).*)",
  ],
};
