/** Shared, dependency-free helpers for Learning OS packages. Pure functions only. */

/** Thrown when a value violates a documented precondition. Never caught silently. */
export class InvariantError extends Error {
  override readonly name = "InvariantError";
}

/** Clamp a finite number to [0, 1]. Rejects NaN and infinities instead of hiding them. */
export function clamp01(x: number): number {
  if (!Number.isFinite(x)) {
    throw new InvariantError(`clamp01: expected a finite number, got ${String(x)}`);
  }
  return Math.min(1, Math.max(0, x));
}

/** Exhaustiveness check for discriminated unions. */
export function assertNever(value: never): never {
  throw new InvariantError(`unexpected value: ${JSON.stringify(value)}`);
}
