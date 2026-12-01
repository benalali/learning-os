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
} from "@learning-os/learner-model";

const NOW = "2026-12-01T12:00:00Z";
let n = 0;
function ev(p: Partial<AttemptEvent> = {}): AttemptEvent {
  n += 1;
  return { id: `e${String(n)}`, skillIds: ["s"], level: 3, outcome: "alone", source: "timed", t1: "2026-12-01T10:00:00Z", ...p };
}
const one = (events: AttemptEvent[], config: LearnerModelConfig = DEFAULT_CONFIG) => {
  const r = estimateSkills(events, config, NOW, ["s"]).find((x) => x.skillId === "s");
  if (r === undefined) throw new Error("missing skill s");
  return r;
};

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
  });
});

describe("states (spec §5)", () => {
  it("unseen without events", () => {
    const r = one([]);
    expect(r.state).toBe("unseen");
    expect(r.mean).toBe(0.5);
    expect(r.evidence).toHaveLength(0);
  });
  it("ten hint successes never make a skill solid (assisted ≠ mastered)", () => {
    const r = one(Array.from({ length: 10 }, () => ev({ outcome: "hint", level: 5 })));
    expect(r.state).toBe("assisted-only");
    expect(r.counts.assistedSuccesses).toBe(10);
    expect(r.counts.independentSuccesses).toBe(0);
    expect(r.mean).toBeLessThan(0.5);
  });
  it("three independent successes incl. level ≥ 3 with high mean are solid", () => {
    expect(one([ev({ level: 1 }), ev({ level: 2 }), ev({ level: 3 })]).state).toBe("solid");
  });
  it("three independent successes all below level 3 are only practising", () => {
    expect(one([ev({ level: 1 }), ev({ level: 2 }), ev({ level: 2 })]).state).toBe("practising");
  });
  it("enough successes but a low mean is not solid", () => {
    const fails = Array.from({ length: 6 }, () => ev({ outcome: "failed" }));
    expect(one([ev(), ev(), ev(), ...fails]).state).toBe("practising");
  });
  it("solution views alone are assisted-only and lower the mean", () => {
    const r = one([ev({ outcome: "solution" })]);
    expect(r.state).toBe("assisted-only");
    expect(r.counts.solutionViews).toBe(1);
    expect(r.mean).toBeLessThan(0.5);
  });
  it("only failures are struggling", () => {
    const r = one([ev({ outcome: "failed" })]);
    expect(r.state).toBe("struggling");
    expect(r.counts.failures).toBe(1);
  });
});

describe("weights (spec §3)", () => {
  it("halves at the half-life and decreases with age", () => {
    expect(eventWeight("timed", 0, DEFAULT_CONFIG)).toBe(1);
    expect(eventWeight("timed", 21, DEFAULT_CONFIG)).toBeCloseTo(0.5, 12);
    expect(eventWeight("timed", 42, DEFAULT_CONFIG)).toBeLessThan(eventWeight("timed", 21, DEFAULT_CONFIG));
    expect(() => eventWeight("timed", -1, DEFAULT_CONFIG)).toThrow(InvariantError);
  });
  it("older evidence moves the mean less", () => {
    const fresh = one([ev({ t1: "2026-12-01T11:00:00Z" })]).mean;
    const old = one([ev({ t1: "2026-10-01T11:00:00Z" })]).mean;
    expect(fresh).toBeGreaterThan(old);
    expect(old).toBeGreaterThan(0.5);
  });
  it("notebook evidence moves the mean at least as much as self-marking", () => {
    expect(one([ev({ source: "notebook" })]).mean).toBeGreaterThan(one([ev({ source: "self" })]).mean);
  });
  it("hint evidence adds assistedCredit to alpha", () => {
    const r = one([ev({ outcome: "hint", t1: NOW })]); // age 0 → weight 1
    expect(r.mean).toBeCloseTo((1 + 0.3) / (2 + 1), 12);
  });
});

describe("uncertainty and evidence (spec §3, PR-21)", () => {
  it("mean lies in [lo, hi] and more evidence narrows the interval", () => {
    const few = one([ev(), ev({ outcome: "failed" })]);
    const many = one(Array.from({ length: 20 }, (_, i) => ev({ outcome: i % 2 === 0 ? "alone" : "failed" })));
    for (const r of [few, many]) {
      expect(r.lo).toBeLessThanOrEqual(r.mean);
      expect(r.mean).toBeLessThanOrEqual(r.hi);
    }
    expect(many.hi - many.lo).toBeLessThan(few.hi - few.lo);
  });
  it("lists every contributing event with its weight", () => {
    const a = ev({ id: "a" });
    const b = ev({ id: "b", outcome: "failed" });
    const r = one([b, a]);
    expect(r.evidence.map((x) => x.eventId).sort()).toEqual(["a", "b"]);
    expect(r.evidence.every((x) => x.weight > 0)).toBe(true);
    expect(r.configVersion).toBe("lm-1.0.0");
  });
  it("counts an event once per distinct skill", () => {
    const res = estimateSkills([ev({ skillIds: ["x", "y", "x"] })], DEFAULT_CONFIG, NOW);
    expect(res.map((r) => r.skillId)).toEqual(["x", "y"]);
    expect(res.every((r) => r.evidence.length === 1)).toBe(true);
  });
  it("is deterministic and independent of input order", () => {
    const events = [ev({ id: "p", t1: "2026-11-01T00:00:00Z" }), ev({ id: "q", outcome: "failed" }), ev({ id: "r", t1: "2026-12-01T10:00:00Z" })];
    const a = estimateSkills(events, DEFAULT_CONFIG, NOW);
    const b = estimateSkills([...events].reverse(), DEFAULT_CONFIG, NOW);
    expect(b).toEqual(a);
  });
});

describe("corrections (spec §1.2)", () => {
  it("a re-mark replaces the original and is not double-counted", () => {
    const a = ev({ id: "a", outcome: "failed" });
    const b = ev({ id: "b", outcome: "alone", supersedes: "a" });
    const r = one([a, b]);
    expect(r.counts.failures).toBe(0);
    expect(r.counts.independentSuccesses).toBe(1);
    expect(r.evidence.map((x) => x.eventId)).toEqual(["b"]);
  });
  it("follows chains", () => {
    const evs = [ev({ id: "a" }), ev({ id: "b", supersedes: "a" }), ev({ id: "c", outcome: "failed", supersedes: "b" })];
    expect(effectiveEvents(evs).map((e) => e.id)).toEqual(["c"]);
  });
  it("rejects unknown targets, double corrections, cycles and self-reference", () => {
    expect(() => effectiveEvents([ev({ id: "a", supersedes: "zzz" })])).toThrow(/unknown event/);
    expect(() => effectiveEvents([ev({ id: "a" }), ev({ id: "b", supersedes: "a" }), ev({ id: "c", supersedes: "a" })])).toThrow(/more than once/);
    expect(() => effectiveEvents([ev({ id: "a", supersedes: "b" }), ev({ id: "b", supersedes: "a" })])).toThrow(/cycle/);
    expect(() => effectiveEvents([ev({ id: "a", supersedes: "a" })])).toThrow(/itself/);
  });
});

describe("validation (spec §1.1, §6)", () => {
  it.each([
    [{ id: " " }, /id must be non-empty/],
    [{ skillIds: [] }, /skillIds must not be empty/],
    [{ skillIds: ["ok", ""] }, /empty ids/],
    [{ level: 0 }, /level/],
    [{ level: 2.5 }, /level/],
    [{ outcome: "maybe" as AttemptEvent["outcome"] }, /unknown outcome/],
    [{ source: "web" as AttemptEvent["source"] }, /unknown source/],
    [{ t1: "2026-12-01" }, /ISO-8601/],
    [{ t1: "2026-12-01T10:00:00" }, /ISO-8601/],
  ])("rejects bad event %j", (patch, msg) => {
    expect(() => estimateSkills([ev(patch)], DEFAULT_CONFIG, NOW)).toThrow(msg);
  });
  it("rejects duplicate ids, future events and a bad now", () => {
    expect(() => estimateSkills([ev({ id: "d" }), ev({ id: "d" })], DEFAULT_CONFIG, NOW)).toThrow(/duplicate/);
    expect(() => estimateSkills([ev({ t1: "2026-12-02T00:00:00Z" })], DEFAULT_CONFIG, NOW)).toThrow(/after now/);
    expect(() => estimateSkills([], DEFAULT_CONFIG, "yesterday")).toThrow(/ISO-8601/);
  });
  it("accepts the default config and rejects each broken constraint", () => {
    expect(validateConfig(DEFAULT_CONFIG)).toBe(DEFAULT_CONFIG);
    const bad: [Partial<LearnerModelConfig>, RegExp][] = [
      [{ version: "" }, /version/],
      [{ prior: { alpha: 0, beta: 1 } }, /prior.alpha/],
      [{ prior: { alpha: 1, beta: -1 } }, /prior.beta/],
      [{ sourceWeight: { notebook: 1, timed: 1, guided: 0.8, self: 0 } }, /sourceWeight.self/],
      [{ sourceWeight: { notebook: 0.5, timed: 1, guided: 0.8, self: 0.6 } }, /PR-12/],
      [{ assistedCredit: 0.6 }, /assistedCredit/],
      [{ halfLifeDays: 0 }, /halfLifeDays/],
      [{ credibleMass: 1 }, /credibleMass/],
      [{ solidMinIndependent: 2.5 }, /solidMinIndependent/],
      [{ solidMinLevel: 6 }, /solidMinLevel/],
      [{ solidMinMean: 0 }, /solidMinMean/],
    ];
    for (const [patch, msg] of bad) {
      expect(() => validateConfig({ ...DEFAULT_CONFIG, ...patch })).toThrow(msg);
      expect(() => estimateSkills([], { ...DEFAULT_CONFIG, ...patch }, NOW)).toThrow(InvariantError);
    }
  });
});
