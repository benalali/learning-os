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
}

export type SkillState = "unseen" | "struggling" | "assisted-only" | "practising" | "solid";

export interface SkillCounts {
  readonly independentSuccesses: number;
  readonly assistedSuccesses: number;
  readonly solutionViews: number;
  readonly failures: number;
  readonly maxIndependentLevel: number;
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
