# syntax=docker/dockerfile:1
FROM ghcr.io/dmno-dev/varlock:1.26.0 AS varlock

FROM oven/bun:1-alpine AS base

FROM base AS deps
WORKDIR /app
COPY package.json bun.lock ./
COPY apps/web/package.json ./apps/web/
COPY packages/i18n/package.json ./packages/i18n/
COPY packages/design-tokens/package.json ./packages/design-tokens/
RUN bun install --frozen-lockfile --filter web

FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY --from=deps /app/apps/web/node_modules ./apps/web/node_modules
COPY apps/web ./apps/web

ARG NEXT_PUBLIC_API_URL
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL

WORKDIR /app/apps/web
# Compile and generate in separate processes so compiler memory is released
# before collecting page data and prerendering. Stop if either phase fails.
# Git does not keep an empty public folder, so create it for the runner stage.
RUN mkdir -p public && bun run build

FROM base AS runner
WORKDIR /app
# hadolint ignore=DL3018
RUN apk add --no-cache ca-certificates libstdc++
COPY --from=varlock /usr/local/bin/varlock /usr/local/bin/varlock
COPY apps/web/.env.schema ./apps/web/.env.schema
ENV NODE_ENV=production

RUN addgroup --system --gid 1001 nodejs && \
    adduser --system --uid 1001 nextjs

COPY --from=builder /app/apps/web/public ./apps/web/public
COPY --from=builder --chown=nextjs:nodejs /app/apps/web/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/apps/web/.next/static ./apps/web/.next/static

USER 1001
EXPOSE 3000
ENV PORT=3000
ENV HOSTNAME="0.0.0.0"

ENTRYPOINT ["varlock", "run", "--path", "./apps/web/", "--"]
CMD ["bun", "apps/web/server.js"]
