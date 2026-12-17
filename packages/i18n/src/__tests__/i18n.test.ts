import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, it } from "node:test";
import {
  arbToMobileArb,
  arbToNestedJson,
  isArbMetadataKey,
  MOBILE_OUTPUT_DIR,
  parseArgs,
  readArbFiles,
  WEB_OUTPUT_DIR,
} from "../../scripts/build.js";

const CAMEL_CASE_KEY = /^[a-z][a-zA-Z0-9]*$/;

describe("i18n ARB source invariants", () => {
  const arbFiles = readArbFiles();
  const baseArb = arbFiles.get("en");

  it("should define the base en.arb locale with valid camelCase keys and descriptions", () => {
    if (!baseArb) {
      throw new Error("packages/i18n/src/en.arb must exist");
    }
    assert.equal(baseArb["@@locale"], "en");

    const messageKeys = Object.keys(baseArb).filter((k) => !isArbMetadataKey(k));
    assert.ok(messageKeys.length > 0, "en.arb must contain at least one message key");

    for (const key of messageKeys) {
      assert.match(key, CAMEL_CASE_KEY, `ARB key "${key}" must be camelCase`);
      const value: string | object | undefined = baseArb[key];
      assert.equal(typeof value, "string", `ARB value for "${key}" must be a string`);
      assert.ok(
        typeof value !== "string" || value.trim().length > 0,
        `ARB value for "${key}" must be non-empty`
      );

      const metadata = baseArb[`@${key}`] as { description?: unknown } | undefined;
      assert.ok(
        metadata &&
          typeof metadata.description === "string" &&
          metadata.description.trim().length > 0,
        `en.arb must define "@${key}.description"`
      );
    }
  });

  it("should keep all locale ARB files in exact key parity with en.arb", () => {
    if (!baseArb) {
      throw new Error("packages/i18n/src/en.arb must exist");
    }
    const baseKeys = Object.keys(baseArb)
      .filter((k) => !isArbMetadataKey(k))
      .sort();

    for (const [locale, arb] of arbFiles) {
      assert.equal(arb["@@locale"], locale, `${locale}.arb must declare "@@locale": "${locale}"`);
      const localeKeys = Object.keys(arb)
        .filter((k) => !isArbMetadataKey(k))
        .sort();
      assert.deepEqual(
        localeKeys,
        baseKeys,
        `${locale}.arb message keys must match en.arb exactly`
      );
      for (const key of localeKeys) {
        assert.equal(typeof arb[key], "string", `${locale}.arb "${key}" must be a string`);
        assert.ok(
          (arb[key] as string).trim().length > 0,
          `${locale}.arb "${key}" must be non-empty`
        );
      }
    }
  });
});

describe("i18n generated artifacts", () => {
  const arbFiles = readArbFiles();

  it("should keep apps/web message JSON files in sync with packages/i18n/src/*.arb", () => {
    const actualFiles = readdirSync(WEB_OUTPUT_DIR)
      .filter((f) => f.endsWith(".json"))
      .sort();
    const expectedFiles = [...arbFiles.keys()].map((locale) => `${locale}.json`).sort();
    assert.deepEqual(
      actualFiles,
      expectedFiles,
      "apps/web/src/config/messages/*.json locales are out of sync — run 'mise i18n:build'"
    );

    for (const [locale, arb] of arbFiles) {
      const actual = readFileSync(join(WEB_OUTPUT_DIR, `${locale}.json`), "utf-8");
      const expected = `${JSON.stringify(arbToNestedJson(arb), null, 2)}\n`;
      assert.equal(
        actual,
        expected,
        `apps/web/src/config/messages/${locale}.json is out of sync — edit packages/i18n/src/${locale}.arb and run 'mise i18n:build'`
      );
    }
  });

  it("should keep apps/mobile ARB files in sync with packages/i18n/src/*.arb", () => {
    const actualFiles = readdirSync(MOBILE_OUTPUT_DIR)
      .filter((f) => f.endsWith(".arb"))
      .sort();
    const expectedFiles = [...arbFiles.keys()].map((locale) => `app_${locale}.arb`).sort();
    assert.deepEqual(
      actualFiles,
      expectedFiles,
      "apps/mobile/lib/i18n/messages/app_*.arb locales are out of sync — run 'mise i18n:build'"
    );

    for (const [locale, arb] of arbFiles) {
      const actual = readFileSync(join(MOBILE_OUTPUT_DIR, `app_${locale}.arb`), "utf-8");
      const expected = `${JSON.stringify(arbToMobileArb(arb, locale), null, 2)}\n`;
      assert.equal(
        actual,
        expected,
        `apps/mobile/lib/i18n/messages/app_${locale}.arb is out of sync — edit packages/i18n/src/${locale}.arb and run 'mise i18n:build'`
      );
    }
  });
});

describe("i18n CLI argument parsing", () => {
  it("should support both --target=<val> and --target <val>", () => {
    assert.deepEqual(parseArgs([]), { target: "all" });
    assert.deepEqual(parseArgs(["--target=web"]), { target: "web" });
    assert.deepEqual(parseArgs(["--target=mobile"]), { target: "mobile" });
    assert.deepEqual(parseArgs(["--target", "web"]), { target: "web" });
    assert.deepEqual(parseArgs(["--target", "mobile"]), { target: "mobile" });
  });
});
