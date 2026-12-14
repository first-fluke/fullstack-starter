import { OTLPTraceExporter } from "@opentelemetry/exporter-trace-otlp-http";
import { FetchInstrumentation } from "@opentelemetry/instrumentation-fetch";
import { HttpInstrumentation } from "@opentelemetry/instrumentation-http";
import { resourceFromAttributes } from "@opentelemetry/resources";
import type { NodeSDKConfiguration } from "@opentelemetry/sdk-node";
import { TraceIdRatioBasedSampler } from "@opentelemetry/sdk-trace";
import { ATTR_SERVICE_NAME } from "@opentelemetry/semantic-conventions";
import { ENV } from "varlock/env";

const TRAILING_SLASHES_RE = /\/+$/;

/**
 * Resolve an OTLP HTTP collector base URL to its trace ingestion path.
 */
export function resolveOtlpTracesUrl(endpoint: string): string {
  const trimmed = endpoint.replace(TRAILING_SLASHES_RE, "");
  return trimmed.endsWith("/v1/traces") ? trimmed : `${trimmed}/v1/traces`;
}

/**
 * Build the NodeSDK configuration for Next.js server-side OpenTelemetry tracing.
 */
export function createNodeSdkConfig(): Partial<NodeSDKConfiguration> {
  const tracesEndpoint = process.env.OTEL_EXPORTER_OTLP_TRACES_ENDPOINT?.trim();
  const otlpEndpoint = ENV.OTEL_EXPORTER_OTLP_ENDPOINT?.trim();
  const url = tracesEndpoint || (otlpEndpoint ? resolveOtlpTracesUrl(otlpEndpoint) : undefined);

  return {
    instrumentations: [new HttpInstrumentation(), new FetchInstrumentation()],

    resource: resourceFromAttributes({
      [ATTR_SERVICE_NAME]: ENV.OTEL_SERVICE_NAME,
    }),

    sampler: new TraceIdRatioBasedSampler(ENV.OTEL_SAMPLE_RATE),

    ...(url ? { traceExporter: new OTLPTraceExporter({ url }) } : { spanProcessors: [] }),

    metricReaders: [],
    logRecordProcessors: [],
  };
}
