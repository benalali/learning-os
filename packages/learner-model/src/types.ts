export const OUTCOMES = ["alone", "hint", "solution", "failed"] as const;
export type Outcome = (typeof OUTCOMES)[number];

export const SOURCES = ["notebook", "timed", "guided", "self"] as const;
export type Source = (typeof SOURCES)[number];

export interface AttemptEvent {
  readonly id: string;
  readonly skillIds: readonly string[];
  readonly level: number;
  readonly outcome: Outcome;
  readonly source: Source;
  /** ISO-8601 instant when the attempt ended. */
  readonly t1: string;
  /** Id of an earlier event this one corrects (re-mark). */
  readonly supersedes?: string;
}

export interface LearnerModelConfig {
  readonly version: string;
  readonly prior: { readonly alpha: number; readonly beta: number };
  readonly sourceWeight: Readonly<Record<Source, number>>;
  readonly assistedCredit: number;
  readonly halfLifeDays: number;
  readonly credibleMass: number;
  readonly solidMinIndependent: number;
  readonly solidMinLevel: number;
  readonly solidMinMean: number;
  /** `solid` also needs the lower credible bound at or above this (AUD-TASK-0015 M-01). */
  readonly solidMinLower: number;
  /** `solid` needs independent successes on at least this many distinct UTC days (M-01). */
  readonly solidMinDistinctDays: number;
  /** The level ≥ solidMinLevel success must still carry at least this decayed weight (M-02). */
  readonly solidLevelMinWeight: number;
  /** `struggling` when the upper credible bound is below this, whatever the history (M-03). */
  readonly strugglingMaxHi: number;
}

export type SkillState = "unseen" | "struggling" | "assisted-only" | "practising" | "solid";

export interface SkillCounts {
  readonly independentSuccesses: number;
  readonly assistedSuccesses: number;
  readonly solutionViews: number;
  readonly failures: number;
  readonly maxIndependentLevel: number;
  /** Distinct UTC days of current independent successes (decayed weight ≥ solidLevelMinWeight); can fall as evidence ages. */
  readonly independentDays: number;
}

export interface EvidenceItem {
  readonly eventId: string;
  readonly weight: number;
  readonly outcome: Outcome;
}

export interface SkillEstimate {
  readonly skillId: string;
  readonly state: SkillState;
  readonly mean: number;
  readonly lo: number;
  readonly hi: number;
  readonly counts: SkillCounts;
  readonly evidence: readonly EvidenceItem[];
  readonly configVersion: string;
}
