import { expect, test } from "bun:test";

test("importing supabase-keys does not start its CLI", () => {
  const { exitCode } = Bun.spawnSync([
    process.execPath,
    "-e",
    `await import("${import.meta.dir}/supabase-keys.ts")`,
  ]);
  expect(exitCode).toBe(0);
});
