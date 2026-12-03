import type { MetadataRoute } from "next";
import { ENV } from "varlock/env";

export default function sitemap(): MetadataRoute.Sitemap {
  const baseUrl = ENV.NEXT_PUBLIC_SITE_URL;

  return [
    {
      url: baseUrl,
      lastModified: new Date(),
      changeFrequency: "weekly",
      priority: 1,
    },
  ];
}
