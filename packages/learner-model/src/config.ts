import { InvariantError } from "@learning-os/shared";
import { SOURCES, type LearnerModelConfig } from "./types.js";

/**
 * lm-1.2.0: initial, uncalibrated values (spec §6); same numbers as lm-1.1.0, new version because the
 * distinct-day rule changed (only current successes count). Change only after an eval-harness run (PR-22).
 */
export const DEFAULT_CONFIG: LearnerModelConfig = Object.freeze({
  version: "lm-1.2.0",
  prior: Object.freeze({ alpha: 1, beta: 1 }),
  sourceWeight: Object.freeze({ notebook: 1.0, timed: 0.9, guided: 0.75, self: 0.6 }),
  assistedCredit: 0.3,
  halfLifeDays: 21,
  credibleMass: 0.9,
  solidMinIndependent: 3,
  solidMinLevel: 3,
  solidMinMean: 0.7,
  solidMinLower: 0.5,
  solidMinDistinctDays: 2,
  solidLevelMinWeight: 0.25,
  strugglingMaxHi: 0.4,
});

const positive = (x: number): boolean => Number.isFinite(x) && x > 0;

/** Throws InvariantError naming the first field that breaks a constraint in spec §6. */
export function validateConfig(c: LearnerModelConfig): LearnerModelConfig {
  const fail = (field: string, why: string): never => {
    throw new InvariantError(`config ${c.version || "(no version)"}: ${field} ${why}`);
  };
  if (c.version.trim() === "") fail("version", "must be non-empty");
  if (!positive(c.prior.alpha)) fail("prior.alpha", "must be > 0");
  if (!positive(c.prior.beta)) fail("prior.beta", "must be > 0");
  for (const s of SOURCES) {
    if (!positive(c.sourceWeight[s])) fail(`sourceWeight.${s}`, "must be > 0");
  }
  const w = c.sourceWeight;
  if (!(w.notebook > w.timed && w.timed > w.guided && w.guided > w.self)) {
    fail("sourceWeight", "must satisfy notebook > timed > guided > self (PR-12)");
  }
  if (!(c.assistedCredit >= 0 && c.assistedCredit <= 0.5)) fail("assistedCredit", "must be in [0, 0.5]");
  if (!positive(c.halfLifeDays)) fail("halfLifeDays", "must be > 0");
  if (!(c.credibleMass > 0 && c.credibleMass < 1)) fail("credibleMass", "must be in (0, 1)");
  if (!(Number.isInteger(c.solidMinIndependent) && c.solidMinIndependent >= 1)) {
    fail("solidMinIndependent", "must be an integer ≥ 1");
  }
  if (!(Number.isInteger(c.solidMinLevel) && c.solidMinLevel >= 1 && c.solidMinLevel <= 5)) {
    fail("solidMinLevel", "must be an integer in [1, 5]");
  }
  if (!(c.solidMinMean > 0 && c.solidMinMean < 1)) fail("solidMinMean", "must be in (0, 1)");
  if (!(c.solidMinLower > 0 && c.solidMinLower < 1)) fail("solidMinLower", "must be in (0, 1)");
  if (!(Number.isInteger(c.solidMinDistinctDays) && c.solidMinDistinctDays >= 1)) {
    fail("solidMinDistinctDays", "must be an integer ≥ 1");
  }
  if (!(c.solidLevelMinWeight > 0 && c.solidLevelMinWeight <= 1)) fail("solidLevelMinWeight", "must be in (0, 1]");
  if (!(c.strugglingMaxHi > 0 && c.strugglingMaxHi < 1)) fail("strugglingMaxHi", "must be in (0, 1)");
  return c;
}
