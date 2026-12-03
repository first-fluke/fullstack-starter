import path from "node:path";
import { fileURLToPath } from "node:url";
import { withSerwist } from "@serwist/turbopack";
import { varlockNextConfigPlugin } from "@varlock/nextjs-integration/plugin";
import type { NextConfig } from "next";
import createNextIntlPlugin from "next-intl/plugin";

const repoRoot = path.join(fileURLToPath(new URL(".", import.meta.url)), "../..");

const withNextIntl = createNextIntlPlugin("./src/lib/i18n/request.ts");

const isDev = process.env.NEXT_PUBLIC_ENABLE_DEVTOOLS === "true";

const securityHeaders = [
  {
    key: "X-DNS-Prefetch-Control",
    value: "on",
  },
  {
    key: "Strict-Transport-Security",
    value: "max-age=63072000; includeSubDomains; preload",
  },
  {
    key: "X-Content-Type-Options",
    value: "nosniff",
  },
  {
    key: "X-Frame-Options",
    value: "DENY",
  },
  {
    key: "X-XSS-Protection",
    value: "1; mode=block",
  },
  {
    key: "Referrer-Policy",
    value: "strict-origin-when-cross-origin",
  },
];

const nextConfig: NextConfig = {
  output: "standalone",
  outputFileTracingRoot: repoRoot,
  poweredByHeader: false,
  reactStrictMode: true,
  reactCompiler: true,
  devIndicators: isDev ? undefined : false,
  images: {
    formats: ["image/avif", "image/webp"],
  },
  logging: isDev
    ? {
        fetches: {
          fullUrl: true,
        },
      }
    : undefined,
  typescript: {
    ignoreBuildErrors: true,
  },
  experimental: {
    typedEnv: true,
    // Limit build memory while upstream worker controls are pending:
    // https://github.com/vercel/next.js/issues/95745
    cpus: 3,
    turbopackFileSystemCacheForBuild: false,
  },
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: securityHeaders,
      },
    ];
  },
};

const withVarlock = varlockNextConfigPlugin({
  freezeIntoBundle: process.env.VERCEL === "1" ? "auto" : false,
});

export default withVarlock(withSerwist(withNextIntl(nextConfig)));
