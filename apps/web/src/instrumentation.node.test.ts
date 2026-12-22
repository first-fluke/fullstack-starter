import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const { sdkOptions, start } = vi.hoisted(() => ({ sdkOptions: vi.fn(), start: vi.fn() }));

vi.mock("@opentelemetry/sdk-node", () => ({
  NodeSDK: class {
    start = start;
    constructor(options: unknown) {
      sdkOptions(options);
    }
  },
}));

vi.mock("@opentelemetry/instrumentation-http", () => ({
  HttpInstrumentation: class {
    instrumentationName = "http";
  },
}));

describe("instrumentation.node", () => {
  beforeEach(() => {
    vi.resetModules();
    vi.clearAllMocks();
    vi.stubEnv("OTEL_EXPORTER_OTLP_ENDPOINT", "");
    vi.stubEnv("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT", "");
  });

  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("does not start without a collector endpoint", async () => {
    await import("@/instrumentation.node");

    expect(start).not.toHaveBeenCalled();
  });

  it.each(["OTEL_EXPORTER_OTLP_ENDPOINT", "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT"])(
    "exports only traces, with server-side instrumentation, when %s is set",
    async (name) => {
      vi.stubEnv(name, "https://collector.example.com");

      await import("@/instrumentation.node");

      expect(start).toHaveBeenCalledOnce();
      expect(sdkOptions).toHaveBeenCalledExactlyOnceWith({
        instrumentations: [expect.objectContaining({ instrumentationName: "http" })],
        metricReaders: [],
        logRecordProcessors: [],
      });
    }
  );
});
