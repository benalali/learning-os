import { describe, expect, it } from "vitest";
import { InvariantError } from "@learning-os/shared";
import {
  DEFAULT_CONFIG,
  betaCdf,
  betaQuantile,
  effectiveEvents,
  estimateSkills,
  eventWeight,
  validateConfig,
  type AttemptEvent,
  type LearnerModelConfig,
  type SkillEstimate,
} from "@learning-os/learner-model";

const NOW = "2026-12-01T12:00:00Z";
const DAY1 = "2026-11-30T09:00:00Z";
const DAY2 = "2026-12-01T09:00:00Z";
/** No forgetting: every event weighs exactly its source weight. */
const NODECAY: LearnerModelConfig = { ...DEFAULT_CONFIG, halfLifeDays: 1e15 };

let n = 0;
function ev(p: Partial<AttemptEvent> = {}): AttemptEvent {
  n += 1;
  return { id: `e${String(n)}`, skillIds: ["s"], level: 3, outcome: "alone", source: "notebook", t1: NOW, ...p };
}
function one(events: AttemptEvent[], config: LearnerModelConfig = DEFAULT_CONFIG): SkillEstimate {
  const r = estimateSkills(events, config, NOW, ["s"]).find((x) => x.skillId === "s");
  if (r === undefined) throw new Error("missing skill s");
  return r;
}
/** Independent successes at the given levels, alternating between two days. */
const alone = (levels: number[], p: Partial<AttemptEvent> = {}): AttemptEvent[] =>
  levels.map((level, i) => ev({ level, t1: i % 2 === 0 ? DAY1 : DAY2, ...p }));

describe("beta helpers", () => {
  it("matches closed forms", () => {
    expect(betaCdf(0.3, 1, 1)).toBeCloseTo(0.3, 10);
    expect(betaCdf(0.5, 2, 2)).toBeCloseTo(0.5, 10);
    expect(betaCdf(0.2, 2, 1)).toBeCloseTo(0.04, 10);
    expect(betaCdf(0.9, 1, 3)).toBeCloseTo(1 - 0.1 ** 3, 10);
    expect(betaCdf(0, 2, 3)).toBe(0);
    expect(betaCdf(1, 2, 3)).toBe(1);
    expect(betaQuantile(0.25, 1, 1)).toBeCloseTo(0.25, 8);
    expect(betaQuantile(0.04, 2, 1)).toBeCloseTo(0.2, 8);
  });
  it("handles small shape parameters (reflection branch)", () => {
    expect(betaCdf(0.5, 0.3, 0.3)).toBeCloseTo(0.5, 8);
  });
  it("rejects invalid input", () => {
    expect(() => betaCdf(0.5, 0, 1)).toThrow(InvariantError);
    expect(() => betaCdf(0.5, 1, Number.POSITIVE_INFINITY)).toThrow(InvariantError);
    expect(() => betaCdf(1.5, 1, 1)).toThrow(InvariantError);
    expect(() => betaQuantile(-0.1, 1, 1)).toThrow(InvariantError);
    expect(() => betaQuantile(1.1, 1, 1)).toThrow(InvariantError);
  });
});

describe("credible interval (spec §3)", () => {
  it("prior only: equal-tailed 90% of Beta(1,1)", () => {
    const r = one([]);
    expect(r.state).toBe("unseen");
    expect(r.mean).toBe(0.5);
    expect(r.lo).toBeCloseTo(0.05, 9);
    expect(r.hi).toBeCloseTo(0.95, 9);
  });
  it("Beta(4,1): quantiles are p^(1/4), and credibleMass is honoured", () => {
    const evs = alone([1, 1, 1]);
    const r = one(evs, NODECAY);
    expect(r.lo).toBeCloseTo(0.05 ** 0.25, 8);
    expect(r.hi).toBeCloseTo(0.95 ** 0.25, 8);
    const r80 = one(evs, { ...NODECAY, credibleMass: 0.8 });
    expect(r80.lo).toBeCloseTo(0.1 ** 0.25, 8);
    expect(r80.hi).toBeCloseTo(0.9 ** 0.25, 8);
  });
  it("mean lies in [lo, hi] and more evidence narrows the interval", () => {
    const few = one([ev(), ev({ outcome: "failed" })]);
    const many = one(Array.from({ length: 20 }, (_, i) => ev({ outcome: i % 2 === 0 ? "alone" : "failed" })));
    for (const r of [few, many]) {
      expect(r.lo).toBeLessThanOrEqual(r.mean);
      expect(r.mean).toBeLessThanOrEqual(r.hi);
    }
    expect(many.hi - many.lo).toBeLessThan(few.hi - few.lo);
  });
});

describe("update rules at age 0 (spec §3)", () => {
  it.each([
    ["alone", 2 / 3],
    ["failed", 1 / 3],
    ["hint", 1.3 / 3],
    ["solution", 1 / 3],
  ] as const)("one %s from a notebook gives the exact mean", (outcome, mean) => {
    expect(one([ev({ outcome })]).mean).toBeCloseTo(mean, 12);
  });
  it("weights by source (PR-12) and accumulates failures with full weight", () => {
    expect(one([ev({ source: "timed" })]).mean).toBeCloseTo(1.9 / 2.9, 12);
    expect(one([ev({ source: "self", outcome: "failed" })]).mean).toBeCloseTo(1 / 2.6, 12);
    expect(one([ev({ outcome: "failed" }), ev({ outcome: "failed" })]).mean).toBeCloseTo(1 / 4, 12);
    expect(one([ev({ outcome: "solution" }), ev({ outcome: "solution" })]).mean).toBeCloseTo(1 / 4, 12);
  });
  it("halves at the half-life", () => {
    expect(eventWeight("notebook", 0, DEFAULT_CONFIG)).toBe(1);
    expect(eventWeight("notebook", 21, DEFAULT_CONFIG)).toBeCloseTo(0.5, 12);
    expect(eventWeight("notebook", 42, DEFAULT_CONFIG)).toBeCloseTo(0.25, 12);
    expect(() => eventWeight("notebook", -1, DEFAULT_CONFIG)).toThrow(InvariantError);
    expect(one([ev({ t1: "2026-11-10T12:00:00Z" })]).mean).toBeCloseTo(1.5 / 2.5, 12);
  });
});

describe("counters and evidence (spec §4, PR-21)", () => {
  it("keeps every counter separate on mixed input", () => {
    const r = one([
      ev({ outcome: "alone", level: 2, t1: DAY1 }),
      ev({ outcome: "alone", level: 4, t1: DAY1 }),
      ev({ outcome: "hint", level: 5 }),
      ev({ outcome: "solution", level: 5 }),
      ev({ outcome: "failed" }),
      ev({ outcome: "failed" }),
    ]);
    expect(r.counts).toEqual({
      independentSuccesses: 2,
      assistedSuccesses: 1,
      solutionViews: 1,
      failures: 2,
      maxIndependentLevel: 4,
      independentDays: 1,
    });
  });
  it("records each event with its exact weight and the config version", () => {
    const old = ev({ id: "old", t1: "2026-11-10T12:00:00Z", source: "guided" });
    const r = one([old], { ...DEFAULT_CONFIG, version: "lm-test-9" });
    expect(r.evidence).toEqual([{ eventId: "old", weight: eventWeight("guided", 21, DEFAULT_CONFIG), outcome: "alone" }]);
    expect(r.configVersion).toBe("lm-test-9");
  });
  it("counts an event once per distinct skill", () => {
    const res = estimateSkills([ev({ skillIds: ["x", "y", "x"] })], DEFAULT_CONFIG, NOW);
    expect(res.map((r) => r.skillId)).toEqual(["x", "y"]);
    expect(res.every((r) => r.evidence.length === 1)).toBe(true);
  });
  it("is deterministic, chronological and independent of input order and offsets", () => {
    const events = [
      ev({ id: "p", t1: "2026-11-30T23:30:00-02:00" }), // 2026-12-01T01:30Z
      ev({ id: "q", outcome: "failed", t1: "2026-12-01T00:30:00Z" }),
      ev({ id: "r", t1: "2026-11-01T00:00:00Z" }),
    ];
    const a = estimateSkills(events, DEFAULT_CONFIG, NOW);
    expect(estimateSkills([...events].reverse(), DEFAULT_CONFIG, NOW)).toEqual(a);
    expect(a[0]?.evidence.map((x) => x.eventId)).toEqual(["r", "q", "p"]);
  });
});

describe("states (spec §5)", () => {
  it("baseline: four independent successes on two days incl. level 3 are solid", () => {
    const r = one(alone([1, 2, 3, 3]), NODECAY);
    expect(r.state).toBe("solid");
    expect(r.lo).toBeGreaterThanOrEqual(0.5);
  });
  it("needs solidMinIndependent independent successes (not one fewer)", () => {
    const strongPrior = { ...NODECAY, prior: { alpha: 30, beta: 1 } };
    expect(one(alone([3, 3]), strongPrior).state).toBe("practising");
    expect(one(alone([3, 3, 3]), strongPrior).state).toBe("solid");
  });
  it("needs successes on distinct days (no massed practice)", () => {
    expect(one(alone([3, 3, 3, 3], { t1: DAY1 }), NODECAY).state).toBe("practising");
  });
  it("needs a current independent success at level ≥ solidMinLevel; assisted levels never count", () => {
    const r = one([...alone([1, 2, 2, 2]), ev({ outcome: "hint", level: 5 }), ev({ outcome: "solution", level: 5 })], NODECAY);
    expect(r.counts.maxIndependentLevel).toBe(2);
    expect(r.state).toBe("practising");
  });
  it("a stale level-5 success does not qualify (AUD-TASK-0015 M-02)", () => {
    const r = one([...alone([1, 1, 1, 1, 1, 1]), ev({ level: 5, t1: "2025-12-01T12:00:00Z" })]);
    expect(r.counts.maxIndependentLevel).toBe(5);
    expect(r.state).toBe("practising");
  });
  it("pins solidMinMean and solidMinLower", () => {
    const evs = alone([3, 3, 3]); // Beta(4,1): mean 0.8, lo 0.4729
    const loose = { ...NODECAY, solidMinLower: 0.4 };
    expect(one(evs, { ...loose, solidMinMean: 0.79 }).state).toBe("solid");
    expect(one(evs, { ...loose, solidMinMean: 0.81 }).state).toBe("practising");
    expect(one(evs, { ...NODECAY, solidMinLower: 0.47 }).state).toBe("solid");
    expect(one(evs, { ...NODECAY, solidMinLower: 0.48 }).state).toBe("practising");
  });
  it("ten hint successes never make a skill solid (assisted ≠ mastered)", () => {
    const r = one(Array.from({ length: 10 }, () => ev({ outcome: "hint", level: 5 })));
    expect(r.state).toBe("assisted-only");
    expect(r.counts.independentSuccesses).toBe(0);
  });
  it("is struggling when current evidence is poor, even after an old success (M-03)", () => {
    const r = one([ev({ t1: "2025-12-01T12:00:00Z" }), ...Array.from({ length: 10 }, () => ev({ outcome: "failed" }))]);
    expect(r.counts.independentSuccesses).toBe(1);
    expect(r.state).toBe("struggling");
  });
  it("a single failure is struggling; a single solution view is assisted-only", () => {
    expect(one([ev({ outcome: "failed" })]).state).toBe("struggling");
    expect(one([ev({ outcome: "solution" })]).state).toBe("assisted-only");
  });
});

describe("corrections (spec §1.2)", () => {
  it("a re-mark replaces the original, is not double-counted, and keeps the attempt time", () => {
    const a = ev({ id: "a", outcome: "failed", t1: "2026-11-10T12:00:00Z" });
    const b = ev({ id: "b", outcome: "alone", supersedes: "a" });
    const r = one([a, b]);
    expect(r.counts.failures).toBe(0);
    expect(r.counts.independentSuccesses).toBe(1);
    expect(r.evidence).toEqual([{ eventId: "b", weight: eventWeight("notebook", 21, DEFAULT_CONFIG), outcome: "alone" }]);
  });
  it("follows chains", () => {
    const evs = [ev({ id: "a", t1: DAY1 }), ev({ id: "b", supersedes: "a", t1: DAY2 }), ev({ id: "c", outcome: "failed", supersedes: "b" })];
    expect(effectiveEvents(evs).map((e) => e.id)).toEqual(["c"]);
    expect(one(evs, DEFAULT_CONFIG).evidence[0]?.weight).toBeCloseTo(eventWeight("notebook", 27 / 24, DEFAULT_CONFIG), 12);
  });
  it("rejects unknown targets, double corrections, cycles, self-reference and back-dated corrections", () => {
    expect(() => effectiveEvents([ev({ id: "a", supersedes: "zzz" })])).toThrow(/unknown event/);
    expect(() => effectiveEvents([ev({ id: "a" }), ev({ id: "b", supersedes: "a" }), ev({ id: "c", supersedes: "a" })])).toThrow(/more than once/);
    expect(() => effectiveEvents([ev({ id: "a", supersedes: "b" }), ev({ id: "b", supersedes: "a" })])).toThrow(/cycle/);
    expect(() => effectiveEvents([ev({ id: "a", supersedes: "a" })])).toThrow(/itself/);
    expect(() => effectiveEvents([ev({ id: "a", t1: DAY2 }), ev({ id: "b", t1: DAY1, supersedes: "a" })])).toThrow(/dated before/);
  });
  it("rejects a future event even when it is superseded (clock skew stays visible)", () => {
    const fa = ev({ id: "fa", t1: "2027-01-01T00:00:00Z" });
    const fb = ev({ id: "fb", t1: "2027-01-02T00:00:00Z", supersedes: "fa" });
    expect(() => estimateSkills([fa, fb], DEFAULT_CONFIG, NOW)).toThrow(/after now/);
  });
});

describe("validation (spec §1.1, §6)", () => {
  it.each([
    [{ id: " " }, /id must be non-empty/],
    [{ skillIds: [] }, /skillIds must not be empty/],
    [{ skillIds: ["ok", ""] }, /empty ids/],
    [{ level: 0 }, /level/],
    [{ level: 6 }, /level/],
    [{ level: 2.5 }, /level/],
    [{ outcome: "maybe" as AttemptEvent["outcome"] }, /unknown outcome/],
    [{ source: "web" as AttemptEvent["source"] }, /unknown source/],
    [{ t1: "2026-12-01" }, /ISO-8601/],
    [{ t1: "2026-12-01T10:00:00" }, /ISO-8601/],
    [{ t1: "2026-02-30T10:00:00Z" }, /ISO-8601/],
    [{ t1: "2026-13-01T10:00:00Z" }, /ISO-8601/],
    [{ t1: "2026-00-10T10:00:00Z" }, /ISO-8601/],
    [{ t1: "2026-04-00T10:00:00Z" }, /ISO-8601/],
  ])("rejects bad event %j", (patch, msg) => {
    expect(() => estimateSkills([ev(patch)], DEFAULT_CONFIG, NOW)).toThrow(msg);
  });
  it("accepts a real leap day", () => {
    expect(() => estimateSkills([ev({ t1: "2024-02-29T10:00:00Z" })], DEFAULT_CONFIG, NOW)).not.toThrow();
  });
  it("rejects duplicate ids, future events and a bad now", () => {
    expect(() => estimateSkills([ev({ id: "d" }), ev({ id: "d" })], DEFAULT_CONFIG, NOW)).toThrow(/duplicate/);
    expect(() => estimateSkills([ev({ t1: "2026-12-02T00:00:00Z" })], DEFAULT_CONFIG, NOW)).toThrow(/after now/);
    expect(() => estimateSkills([], DEFAULT_CONFIG, "yesterday")).toThrow(/ISO-8601/);
  });
  it("accepts the default config and rejects each broken constraint on both sides", () => {
    expect(validateConfig(DEFAULT_CONFIG)).toBe(DEFAULT_CONFIG);
    const w = DEFAULT_CONFIG.sourceWeight;
    const bad: [Partial<LearnerModelConfig>, RegExp][] = [
      [{ version: "" }, /version/],
      [{ prior: { alpha: 0, beta: 1 } }, /prior.alpha/],
      [{ prior: { alpha: 1, beta: -1 } }, /prior.beta/],
      [{ sourceWeight: { ...w, self: 0 } }, /sourceWeight.self/],
      [{ sourceWeight: { ...w, notebook: 0.9 } }, /PR-12/],
      [{ sourceWeight: { ...w, guided: 0.9 } }, /PR-12/],
      [{ sourceWeight: { ...w, self: 0.75 } }, /PR-12/],
      [{ assistedCredit: 0.6 }, /assistedCredit/],
      [{ assistedCredit: -0.1 }, /assistedCredit/],
      [{ halfLifeDays: 0 }, /halfLifeDays/],
      [{ credibleMass: 1 }, /credibleMass/],
      [{ credibleMass: 0 }, /credibleMass/],
      [{ solidMinIndependent: 2.5 }, /solidMinIndependent/],
      [{ solidMinIndependent: 0 }, /solidMinIndependent/],
      [{ solidMinLevel: 6 }, /solidMinLevel/],
      [{ solidMinLevel: 0 }, /solidMinLevel/],
      [{ solidMinMean: 0 }, /solidMinMean/],
      [{ solidMinMean: 1 }, /solidMinMean/],
      [{ solidMinLower: 0 }, /solidMinLower/],
      [{ solidMinLower: 1 }, /solidMinLower/],
      [{ solidMinDistinctDays: 0 }, /solidMinDistinctDays/],
      [{ solidMinDistinctDays: 1.5 }, /solidMinDistinctDays/],
      [{ solidLevelMinWeight: 0 }, /solidLevelMinWeight/],
      [{ solidLevelMinWeight: 1.1 }, /solidLevelMinWeight/],
      [{ strugglingMaxHi: 0 }, /strugglingMaxHi/],
      [{ strugglingMaxHi: 1 }, /strugglingMaxHi/],
    ];
    for (const [patch, msg] of bad) {
      expect(() => validateConfig({ ...DEFAULT_CONFIG, ...patch })).toThrow(msg);
      expect(() => estimateSkills([], { ...DEFAULT_CONFIG, ...patch }, NOW)).toThrow(InvariantError);
    }
  });
});
