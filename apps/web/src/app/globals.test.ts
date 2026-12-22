// @vitest-environment node
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import tailwindcss from "@tailwindcss/postcss";
import postcss, { type Root } from "postcss";
import { beforeAll, describe, expect, it } from "vitest";

const from = fileURLToPath(new URL("./globals.css", import.meta.url));

let stylesheet: Root;

/** Values set for a variable by top-level rules, in cascade order. */
function declaredValues(selector: string, variable: string): string[] {
  const values: string[] = [];
  stylesheet.each((node) => {
    if (node.type === "rule" && node.selector === selector) {
      node.walkDecls(variable, (declaration) => {
        values.push(declaration.value);
      });
    }
  });
  return values;
}

describe("globals.css", () => {
  beforeAll(async () => {
    const result = await postcss([tailwindcss({ optimize: false })]).process(
      await readFile(from, "utf8"),
      { from }
    );
    stylesheet = postcss.parse(result.css);
  });

  it("loads the generated design tokens", () => {
    expect(declaredValues(":root", "--success")).toHaveLength(1);
    expect(declaredValues(".dark", "--sidebar")).toHaveLength(1);
  });

  it("keeps the app colours over the generated ones", () => {
    expect(declaredValues(":root", "--primary").at(-1)).toBe("hsl(0 0% 9%)");
    expect(declaredValues(".dark", "--primary").at(-1)).toBe("hsl(0 0% 98%)");
    expect(declaredValues(":root", "--radius").at(-1)).toBe("0.5rem");
  });
});
