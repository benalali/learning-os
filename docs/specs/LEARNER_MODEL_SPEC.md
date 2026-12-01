# Learner model specification (v1)

**Status:** draft for T-203 (ADR-011: written from scratch; no parity with the old artifact).
**Requirements:** PR-01, PR-02, PR-10, PR-12, PR-20, PR-21, PR-22; CLAUDE.md §3.5 (assisted ≠ mastered), §5 (versioned config, pure functions).

The learner model turns attempt events into a per-skill estimate of what the learner can do **unassisted**, with its uncertainty and the evidence behind it. It is a pure function of (events, config, time). Nothing here reads a clock, a database or the network.

## 1. Inputs

### 1.1 Attempt event (append-only)

| Field | Type | Notes |
|---|---|---|
| `id` | string | unique |
| `skillIds` | string[] (≥1) | skills the exercise exercises |
| `level` | integer 1–5 | exercise difficulty level |
| `outcome` | `alone` \| `hint` \| `solution` \| `failed` | PR-10 |
| `source` | `notebook` \| `timed` \| `guided` \| `self` | PR-12 |
| `t1` | ISO-8601 instant | when the attempt ended |
| `supersedes` | string? | id of an earlier event this one corrects (re-mark, PR-10) |

Validation is strict: an event that breaks any rule above is **rejected with a reason**, never silently dropped or repaired. A `supersedes` reference to an unknown id is an error.

### 1.2 Corrections

If event B has `supersedes: A`, A is ignored and B counts instead. Chains are followed (C supersedes B supersedes A → only C counts). A cycle is an error.

## 2. Evidence classes

- **Independent:** `outcome = alone`.
- **Assisted:** `outcome ∈ {hint, solution}`.
- **Failure:** `outcome = failed`.

Independent and assisted evidence are counted and reported **separately**, always (PR-20, CLAUDE.md §3.5).

## 3. Estimate per skill

A Beta(α, β) posterior over "probability of solving an exercise of this skill alone", starting from the prior `(α0, β0)`.

For each counted event that lists the skill, with age `Δ = now − t1` in days:

- weight `w = sourceWeight[source] × decay(Δ)`, where `decay(Δ) = 0.5^(Δ / halfLifeDays)`
- `alone` → `α += w`
- `failed` → `β += w`
- `hint` → `α += w × assistedCredit`, `β += w × (1 − assistedCredit)`
- `solution` → `β += w` (seeing the solution is evidence of not solving alone)

`assistedCredit ≤ 0.5` is enforced by config validation (TECHNICAL_ARCHITECTURE §4: assisted outcomes capped at 0.5).

Reported values:

- `mean = α / (α + β)`
- `uncertainty` = the 90% equal-tailed credible interval of the Beta posterior, `[lo, hi]`
- `evidence` = the ids of every event that contributed, with its weight (PR-21)

Events with `t1` after `now` are an error (clock skew must be visible, not absorbed).

## 4. Counters per skill (not decayed)

`independentSuccesses`, `assistedSuccesses` (hint outcomes), `solutionViews`, `failures`, and `maxIndependentLevel` (highest level of an `alone` event; 0 if none).

## 5. States (explicit rules, first match wins)

| State | Rule |
|---|---|
| `unseen` | no counted events |
| `solid` | `independentSuccesses ≥ solidMinIndependent` **and** `maxIndependentLevel ≥ solidMinLevel` **and** `mean ≥ solidMinMean` |
| `practising` | `independentSuccesses ≥ 1` |
| `assisted-only` | `assistedSuccesses + solutionViews ≥ 1` and no independent success |
| `struggling` | only failures |

`solid` never depends on assisted evidence (PR-20: "≥3 independent successes incl. one at level ≥3"). A skill with ten hint-assisted successes is `assisted-only`, not `solid`.

## 6. Configuration (versioned)

```ts
interface LearnerModelConfig {
  version: string;               // e.g. "lm-1.0.0"; recorded in every output
  prior: { alpha: number; beta: number };            // > 0
  sourceWeight: Record<"notebook" | "timed" | "guided" | "self", number>; // notebook ≥ timed ≥ guided ≥ self > 0 (PR-12)
  assistedCredit: number;        // 0 ≤ x ≤ 0.5
  halfLifeDays: number;          // > 0
  credibleMass: number;          // 0.9
  solidMinIndependent: number;   // 3
  solidMinLevel: number;         // 3
  solidMinMean: number;          // 0.7
}
```

Initial values (`lm-1.0.0`, uncalibrated, to be checked by the eval harness T-204 before any change, PR-22): prior (1, 1); weights notebook 1.0, timed 1.0, guided 0.8, self 0.6; assistedCredit 0.3; halfLifeDays 21; credibleMass 0.9; solid thresholds 3 / 3 / 0.7.

A config that breaks any constraint in the comments is rejected at load time with the failing field named.

## 7. Output

```ts
interface SkillEstimate {
  skillId: string;
  state: "unseen" | "struggling" | "assisted-only" | "practising" | "solid";
  mean: number; lo: number; hi: number;
  counts: { independentSuccesses: number; assistedSuccesses: number; solutionViews: number; failures: number; maxIndependentLevel: number };
  evidence: { eventId: string; weight: number; outcome: string }[];
  configVersion: string;
}
```

## 8. Test obligations (T-203 acceptance)

Each rule above has at least one test; additionally:

1. Ten `hint` successes never make a skill `solid`; three `alone` at level ≥ 3 with high mean do.
2. A re-mark (`supersedes`) replaces, never double-counts.
3. Older evidence weighs less (monotone in Δ); weight halves at `halfLifeDays`.
4. Source ordering: same outcome from `notebook` moves the mean at least as much as from `self`.
5. `mean` stays within `[lo, hi]`; more evidence narrows the interval.
6. Invalid events, invalid configs, future `t1`, unknown or cyclic `supersedes` → explicit errors.
7. Output is deterministic for the same (events, config, now).
8. ≥ 90% branch coverage for the package.

## 9. Out of scope for v1

Prerequisite propagation between skills, FSRS scheduling, planner priority (T-205), and calibration (T-204).
