import { mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { basename, join } from "node:path";

export const SOURCE_DIR = join(import.meta.dirname, "../src");
export const WEB_OUTPUT_DIR = join(import.meta.dirname, "../../../apps/web/src/config/messages");

export type ArbFile = Record<string, string | object>;
export interface NestedJson {
  [key: string]: string | NestedJson;
}

export function readArbFiles(): Map<string, ArbFile> {
  const files = readdirSync(SOURCE_DIR).filter((file) => file.endsWith(".arb"));
  return new Map(
    files.map((file) => [
      basename(file, ".arb"),
      JSON.parse(readFileSync(join(SOURCE_DIR, file), "utf-8")),
    ])
  );
}

const COMMON_KEYS = ["loading", "error", "save", "cancel", "confirm", "delete", "retry"];

export function isArbMetadataKey(key: string): boolean {
  return key.startsWith("@");
}

export function arbToNestedJson(arb: ArbFile): NestedJson {
  const result: NestedJson = {};
  for (const [key, value] of Object.entries(arb)) {
    if (isArbMetadataKey(key)) continue;
    if (COMMON_KEYS.includes(key)) {
      result.common ??= {};
      (result.common as NestedJson)[key] = value as string;
    } else {
      result[key === "appTitle" ? "title" : key] = value as string;
    }
  }
  return result;
}

// Mobile reads the ARB files in src/ directly (apps/mobile/l10n.yaml).
if (import.meta.main) {
  rmSync(WEB_OUTPUT_DIR, { recursive: true, force: true });
  mkdirSync(WEB_OUTPUT_DIR, { recursive: true });
  for (const [locale, arb] of readArbFiles()) {
    const path = join(WEB_OUTPUT_DIR, `${locale}.json`);
    writeFileSync(path, `${JSON.stringify(arbToNestedJson(arb), null, 2)}\n`);
    console.log(`Created: ${path}`);
  }
}
