import { InvariantError } from "@learning-os/shared";
import { betaQuantile } from "./beta.js";
import { validateConfig } from "./config.js";
import { countedEvents, parseInstant } from "./events.js";
import type { AttemptEvent, EvidenceItem, LearnerModelConfig, SkillEstimate, SkillState } from "./types.js";

const DAY_MS = 86_400_000;

/** Spec §3: weight of one event at age Δ days. Expects a config already checked by validateConfig. */
export function eventWeight(source: AttemptEvent["source"], ageDays: number, config: LearnerModelConfig): number {
  if (!(ageDays >= 0)) throw new InvariantError(`eventWeight: age must be ≥ 0, got ${String(ageDays)}`);
  return config.sourceWeight[source] * 0.5 ** (ageDays / config.halfLifeDays);
}

interface Acc {
  alpha: number;
  beta: number;
  independentSuccesses: number;
  assistedSuccesses: number;
  solutionViews: number;
  failures: number;
  maxIndependentLevel: number;
  /** Highest level among independent successes whose decayed weight ≥ solidLevelMinWeight. */
  currentIndependentLevel: number;
  /** Distinct UTC days of independent successes whose decayed weight ≥ solidLevelMinWeight. */
  independentDays: Set<string>;
  evidence: EvidenceItem[];
}

function deriveState(acc: Acc, mean: number, lo: number, hi: number, c: LearnerModelConfig): SkillState {
  if (acc.evidence.length === 0) return "unseen";
  if (
    acc.independentSuccesses >= c.solidMinIndependent &&
    acc.independentDays.size >= c.solidMinDistinctDays &&
    acc.currentIndependentLevel >= c.solidMinLevel &&
    mean >= c.solidMinMean &&
    lo >= c.solidMinLower
  ) {
    return "solid";
  }
  if (hi < c.strugglingMaxHi) return "struggling";
  if (acc.independentSuccesses >= 1) return "practising";
  if (acc.assistedSuccesses + acc.solutionViews >= 1) return "assisted-only";
  return "struggling";
}

/**
 * Pure: per-skill estimates from (events, config, now). Skills listed in `skillIds` but with no
 * events are returned as `unseen`. Output is sorted by skillId and deterministic.
 */
export function estimateSkills(
  events: readonly AttemptEvent[],
  config: LearnerModelConfig,
  now: string,
  skillIds: readonly string[] = [],
): SkillEstimate[] {
  validateConfig(config);
  const nowMs = parseInstant(now, "now");
  const counted = countedEvents(events, nowMs);
  const accs = new Map<string, Acc>();
  const accFor = (skill: string): Acc => {
    let a = accs.get(skill);
    if (a === undefined) {
      a = {
        alpha: config.prior.alpha,
        beta: config.prior.beta,
        independentSuccesses: 0,
        assistedSuccesses: 0,
        solutionViews: 0,
        failures: 0,
        maxIndependentLevel: 0,
        currentIndependentLevel: 0,
        independentDays: new Set<string>(),
        evidence: [],
      };
      accs.set(skill, a);
    }
    return a;
  };
  for (const s of skillIds) accFor(s);

  // Chronological by attempt instant, then id: deterministic whatever the input order or offsets.
  const ordered = [...counted].sort((x, y) =>
    x.attemptMs === y.attemptMs ? (x.event.id < y.event.id ? -1 : 1) : x.attemptMs - y.attemptMs,
  );
  for (const { event: e, attemptMs } of ordered) {
    const w = eventWeight(e.source, (nowMs - attemptMs) / DAY_MS, config);
    for (const skill of new Set(e.skillIds)) {
      const a = accFor(skill);
      switch (e.outcome) {
        case "alone":
          a.alpha += w;
          a.independentSuccesses += 1;
          a.maxIndependentLevel = Math.max(a.maxIndependentLevel, e.level);
          if (w >= config.solidLevelMinWeight) {
            // Only current successes count towards the level and spacing conditions (AUD-TASK-0018 N-01).
            a.currentIndependentLevel = Math.max(a.currentIndependentLevel, e.level);
            a.independentDays.add(new Date(attemptMs).toISOString().slice(0, 10));
          }
          break;
        case "failed":
          a.beta += w;
          a.failures += 1;
          break;
        case "hint":
          a.alpha += w * config.assistedCredit;
          a.beta += w * (1 - config.assistedCredit);
          a.assistedSuccesses += 1;
          break;
        case "solution":
          a.beta += w;
          a.solutionViews += 1;
          break;
      }
      a.evidence.push({ eventId: e.id, weight: w, outcome: e.outcome });
    }
  }

  const tail = (1 - config.credibleMass) / 2;
  return [...accs.entries()]
    .sort(([x], [y]) => (x < y ? -1 : x > y ? 1 : 0))
    .map(([skillId, a]) => {
      const mean = a.alpha / (a.alpha + a.beta);
      const lo = betaQuantile(tail, a.alpha, a.beta);
      const hi = betaQuantile(1 - tail, a.alpha, a.beta);
      return {
        skillId,
        state: deriveState(a, mean, lo, hi, config),
        mean,
        lo,
        hi,
        counts: {
          independentSuccesses: a.independentSuccesses,
          assistedSuccesses: a.assistedSuccesses,
          solutionViews: a.solutionViews,
          failures: a.failures,
          maxIndependentLevel: a.maxIndependentLevel,
          independentDays: a.independentDays.size,
        },
        evidence: a.evidence,
        configVersion: config.version,
      };
    });
}
