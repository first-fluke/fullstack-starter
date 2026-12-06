import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";

const SCHEMAS = [
  "./",
  "./apps/api/",
  "./apps/worker/",
  "./apps/web/",
  "./apps/mobile/",
  "./apps/infra/",
  "./apps/infra/freemium/",
];

const KEY_LINE = /^([A-Z][A-Z0-9_]*)=/;
const DIRECTIVE_LINE = /^#\s*@/;
const NEWLINE_RE = /\r?\n/;
const COMMENT_PREFIX_RE = /^#+\s*/;

function validateSchemaFile(schemaDir: string): string[] {
  const filePath = resolve(join(schemaDir, ".env.schema"));
  const lines = readFileSync(filePath, "utf-8").split(NEWLINE_RE);
  const errors: string[] = [];

  for (let i = 0; i < lines.length; i++) {
    const match = KEY_LINE.exec(lines[i]);
    if (!match) {
      continue;
    }

    const key = match[1];
    const comments: string[] = [];
    for (let j = i - 1; j >= 0; j--) {
      const prev = lines[j];
      if (!prev.startsWith("#") || prev.startsWith("# ---")) {
        break;
      }
      comments.push(prev);
    }

    const hasType = comments.some((c) => c.includes("@type="));
    const hasDescription = comments.some(
      (c) => !DIRECTIVE_LINE.test(c) && c.replace(COMMENT_PREFIX_RE, "").trim().length > 0
    );

    if (!hasDescription) {
      errors.push(`${schemaDir}.env.schema:${i + 1}: ${key} is missing a description comment`);
    }
    if (!hasType) {
      errors.push(`${schemaDir}.env.schema:${i + 1}: ${key} is missing a @type= annotation`);
    }
  }

  return errors;
}

const allErrors = SCHEMAS.flatMap(validateSchemaFile);
if (allErrors.length > 0) {
  console.error("Environment schema metadata check failed:");
  for (const error of allErrors) {
    console.error(`  - ${error}`);
  }
  process.exit(1);
}

console.log(
  `✅ Verified description and @type metadata across ${SCHEMAS.length} .env.schema files`
);
