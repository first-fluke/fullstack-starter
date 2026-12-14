import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const { mockEnv, mockOtlpTraceExporter } = vi.hoisted(() => ({
  mockEnv: {
    OTEL_EXPORTER_OTLP_ENDPOINT: "" as string | undefined,
    OTEL_SERVICE_NAME: "web",
    OTEL_SAMPLE_RATE: 0.1,
  },
  mockOtlpTraceExporter: vi.fn(),
}));

vi.mock("varlock/env", () => ({
  ENV: mockEnv,
}));

vi.mock("@opentelemetry/exporter-trace-otlp-http", () => ({
  OTLPTraceExporter: class {
    url?: string;
    constructor(config?: { url?: string }) {
      mockOtlpTraceExporter(config);
      this.url = config?.url;
    }
  },
}));

import { createNodeSdkConfig, resolveOtlpTracesUrl } from "@/instrumentation.config";

describe("resolveOtlpTracesUrl", () => {
  it("appends /v1/traces to base collector URLs", () => {
    expect(resolveOtlpTracesUrl("https://collector.example.com")).toBe(
      "https://collector.example.com/v1/traces"
    );
    expect(resolveOtlpTracesUrl("https://collector.example.com/")).toBe(
      "https://collector.example.com/v1/traces"
    );
  });

  it("preserves URLs that already end with /v1/traces", () => {
    expect(resolveOtlpTracesUrl("https://collector.example.com/v1/traces")).toBe(
      "https://collector.example.com/v1/traces"
    );
    expect(resolveOtlpTracesUrl("https://collector.example.com/v1/traces/")).toBe(
      "https://collector.example.com/v1/traces"
    );
  });
});

describe("createNodeSdkConfig", () => {
  const originalTracesEndpoint = process.env.OTEL_EXPORTER_OTLP_TRACES_ENDPOINT;

  beforeEach(() => {
    mockEnv.OTEL_EXPORTER_OTLP_ENDPOINT = "";
    mockEnv.OTEL_SERVICE_NAME = "web";
    mockEnv.OTEL_SAMPLE_RATE = 0.1;
    delete process.env.OTEL_EXPORTER_OTLP_TRACES_ENDPOINT;
    mockOtlpTraceExporter.mockClear();
  });

  afterEach(() => {
    if (originalTracesEndpoint === undefined) {
      delete process.env.OTEL_EXPORTER_OTLP_TRACES_ENDPOINT;
    } else {
      process.env.OTEL_EXPORTER_OTLP_TRACES_ENDPOINT = originalTracesEndpoint;
    }
  });

  it("disables span processors when no OTLP endpoint is configured", () => {
    const config = createNodeSdkConfig();

    expect(mockOtlpTraceExporter).not.toHaveBeenCalled();
    expect(config.traceExporter).toBeUndefined();
    expect(config.spanProcessors).toEqual([]);
    expect(config.metricReaders).toEqual([]);
    expect(config.logRecordProcessors).toEqual([]);
  });

  it("configures OTLPTraceExporter from OTEL_EXPORTER_OTLP_ENDPOINT", () => {
    mockEnv.OTEL_EXPORTER_OTLP_ENDPOINT = "https://telemetry.googleapis.com";

    const config = createNodeSdkConfig();

    expect(mockOtlpTraceExporter).toHaveBeenCalledWith({
      url: "https://telemetry.googleapis.com/v1/traces",
    });
    expect(config.traceExporter).toBeDefined();
    expect(config.spanProcessors).toBeUndefined();
  });

  it("prefers OTEL_EXPORTER_OTLP_TRACES_ENDPOINT when set", () => {
    mockEnv.OTEL_EXPORTER_OTLP_ENDPOINT = "https://telemetry.googleapis.com";
    process.env.OTEL_EXPORTER_OTLP_TRACES_ENDPOINT = "https://custom.example.com/traces";

    const config = createNodeSdkConfig();

    expect(mockOtlpTraceExporter).toHaveBeenCalledWith({
      url: "https://custom.example.com/traces",
    });
    expect(config.traceExporter).toBeDefined();
  });
});
