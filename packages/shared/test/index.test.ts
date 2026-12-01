import { describe, expect, it } from "vitest";
import { InvariantError, assertNever, clamp01 } from "../src/index.js";

describe("clamp01", () => {
  it.each([
    [-0.5, 0],
    [0, 0],
    [0.25, 0.25],
    [1, 1],
    [3, 1],
  ])("clamp01(%d) = %d", (input, expected) => {
    expect(clamp01(input)).toBe(expected);
  });

  it.each([Number.NaN, Number.POSITIVE_INFINITY, Number.NEGATIVE_INFINITY])("rejects %d", (input) => {
    expect(() => clamp01(input)).toThrow(InvariantError);
  });
});

describe("assertNever", () => {
  it("throws with the offending value", () => {
    expect(() => assertNever("x" as never)).toThrow(/unexpected value: "x"/);
  });
});
