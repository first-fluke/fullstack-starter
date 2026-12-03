import type { MetadataRoute } from "next";
import { ENV } from "varlock/env";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/",
    },
    sitemap: `${ENV.NEXT_PUBLIC_SITE_URL}/sitemap.xml`,
  };
}
