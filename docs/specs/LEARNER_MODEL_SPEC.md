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

Validation is strict: an event that breaks any rule above is **rejected with a reason**, never silently dropped or repaired. Impossible calendar dates (e.g. 2026-02-30) are rejected, not rolled over. A `supersedes` reference to an unknown id is an error. Any event with `t1` after `now` is an error, **including superseded ones** (clock skew stays visible).

### 1.2 Corrections

If event B has `supersedes: A`, A is ignored and B counts instead. Chains are followed (C supersedes B supersedes A → only C counts). A cycle is an error, and so is a second correction of the same event or a correction dated before its target. **A correction is weighted by the original attempt's `t1`** (the root of the chain), so re-marking later never makes evidence look fresher than it is.

## 2. Evidence classes

- **Independent:** `outcome = alone`.
- **Assisted:** `outcome ∈ {hint, solution}`.
- **Failure:** `outcome = failed`.

Independent and assisted evidence are counted and reported **separately**, always (PR-20, CLAUDE.md §3.5).

## 3. Estimate per skill

A Beta(α, β) posterior over "probability of solving an exercise of this skill alone", starting from the prior `(α0, β0)`.

For each counted event that lists the skill (once per distinct skill), with age `Δ = now − t1(original attempt)` in days:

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

Rationale notes (v1 simplifications, to be evaluated in T-204):
- **Hints** move the unassisted estimate down (`β` gets `1 − assistedCredit` of the weight): a hint shows the learner could not finish alone. T-204 compares this with counting hints only in the counter.
- **Multi-skill exercises** give full weight to every listed skill. T-204 compares this with splitting the weight.
- Evidence is listed in chronological order of the original attempt, then by id.

## 4. Counters per skill

`independentSuccesses`, `assistedSuccesses` (hint outcomes), `solutionViews`, `failures`, `maxIndependentLevel` (highest level of an `alone` event; 0 if none) and `independentDays` (distinct UTC calendar days, of the original attempt time, with an `alone` event whose decayed weight is ≥ `solidLevelMinWeight`; old successes do not count as a second day). All counters except `independentDays` are raw lifetime counts. `independentDays` depends on decay and on `now`, so it can fall from one day to the next and must not be shown as a lifetime count. The `solid` rule also uses decayed quantities (below).

## 5. States (explicit rules, first match wins)

| State | Rule |
|---|---|
| `unseen` | no counted events |
| `solid` | `independentSuccesses ≥ solidMinIndependent` **and** `independentDays ≥ solidMinDistinctDays` **and** an `alone` event at level ≥ `solidMinLevel` whose decayed weight is ≥ `solidLevelMinWeight` **and** `mean ≥ solidMinMean` **and** `lo ≥ solidMinLower` |
| `struggling` | `hi < strugglingMaxHi` (current evidence is poor, whatever the history) |
| `practising` | `independentSuccesses ≥ 1` |
| `assisted-only` | `assistedSuccesses + solutionViews ≥ 1` and no independent success |
| `struggling` | only failures |

`solid` never depends on assisted evidence (PR-20: "≥3 independent successes incl. one at level ≥3"; the PR-20 numbers are minimums, the extra conditions come from AUD-TASK-0015 M-01..M-03). A skill with ten hint-assisted successes is `assisted-only`, not `solid`. A stale high-level success, massed practice in one sitting within one UTC day, or an interval that still allows a low success rate cannot produce `solid`.

**Known v1 limitations (AUD-TASK-0018; evaluated in T-204 before states are shown):**
- *Spacing uses UTC calendar days.* A single sitting that crosses 00:00 UTC (02:00 Israel winter time, 03:00 summer time) counts as two days (N-01). The model has no learner time zone yet; T-204 evaluates a minimum gap between qualifying successes or the learner's local day.
- *Level pooling.* The posterior pools all levels, and the level condition needs only one current success at level ≥ `solidMinLevel`. Many easy successes plus one level-3 success can reach `solid` while most level-3 attempts fail (N-02). T-204 evaluates a level-aware condition (for example a separate posterior over level ≥ `solidMinLevel` attempts).
- *`struggling` can hide a recent turn-around*, because the posterior pools the last weeks (N-03). T-204 evaluates a recency signal; T-205 shows the recent run next to the state.
- *Time-driven changes.* A `solid` skill can drop to `practising` with no new attempt, in three ways: its level-3 evidence ages below `solidLevelMinWeight` (about 42 days for notebook, 26 for self), its second day ages below it, or `lo` falls as the weights decay. T-205 must attribute such changes to ageing, not to an attempt (N-06, AUD-TASK-0020 L10-05, PR-21).
- *Delayed retrieval does not count as spacing.* Only successes above the floor count as days, so a success after a long gap (for example level-3 work 45 days ago and again today) gives one day; self-marked practice about monthly can never reach two days. T-204 evaluates a gap-based spacing rule that lets an older success provide spacing but not currency, without letting a weight-0 success count (AUD-TASK-0020 L10-04).
- *The count condition uses all independent successes*, including old ones below the floor; `lo` usually guards this (AUD-TASK-0020 L10-07, evaluated in T-204).

An `unseen` skill reports the prior (mean 0.5, interval [0.05, 0.95]); a UI must show "no evidence yet", never "50%". Attributing a **change** of state to specific attempts (PR-21) is the planner/UI's job (T-205), using the evidence list.

## 6. Configuration (versioned)

```ts
interface LearnerModelConfig {
  version: string;               // e.g. "lm-1.0.0"; recorded in every output
  prior: { alpha: number; beta: number };            // > 0
  sourceWeight: Record<"notebook" | "timed" | "guided" | "self", number>; // notebook > timed > guided > self > 0 (PR-12, strict)
  assistedCredit: number;        // 0 ≤ x ≤ 0.5
  halfLifeDays: number;          // > 0
  credibleMass: number;          // 0.9
  solidMinIndependent: number;   // 3
  solidMinLevel: number;         // 3
  solidMinMean: number;          // 0.7
  solidMinLower: number;         // 0.5, lower credible bound for solid
  solidMinDistinctDays: number;  // 2
  solidLevelMinWeight: number;   // 0.25, minimum decayed weight of a success that counts for the level and the day conditions
  strugglingMaxHi: number;       // 0.4, upper credible bound below which the skill is struggling
}
```

Initial values (`lm-1.2.0`, uncalibrated, to be checked by the eval harness T-204 before any change, PR-22): prior (1, 1); weights notebook 1.0, timed 0.9, guided 0.75, self 0.6; assistedCredit 0.3; halfLifeDays 21; credibleMass 0.9; solid thresholds 3 independent / level 3 / mean 0.7 / lower bound 0.5 / 2 days / level weight 0.25; strugglingMaxHi 0.4. (`lm-1.0.0` was the first draft and `lm-1.1.0` had the same numbers with a distinct-day rule that also counted decayed successes; neither was used by a learner.)

**States are not shown to a learner until T-204 has evaluated these thresholds** (AUD-TASK-0015 condition).

A config that breaks any constraint in the comments is rejected at load time with the failing field named.

## 7. Output

```ts
interface SkillEstimate {
  skillId: string;
  state: "unseen" | "struggling" | "assisted-only" | "practising" | "solid";
  mean: number; lo: number; hi: number;
  counts: { independentSuccesses: number; assistedSuccesses: number; solutionViews: number; failures: number; maxIndependentLevel: number; independentDays: number };
  evidence: { eventId: string; weight: number; outcome: string }[];
  configVersion: string;
}
```

## 8. Test obligations (T-203 acceptance)

Each rule above has at least one test; additionally:

1. Ten `hint` successes never make a skill `solid`; each `solid` condition is pinned on its boundary (count, days, current level, level weight, mean, lower bound), and so is `strugglingMaxHi`; a level-5 `hint` or `solution` never raises the qualifying level, tested on evidence where only the level condition fails; a decayed success does not count as a second day.
2. A re-mark (`supersedes`) replaces, never double-counts, and keeps the original attempt time.
3. Older evidence weighs less (monotone in Δ); weight halves at `halfLifeDays`.
4. Source ordering: same outcome from `notebook` moves the mean at least as much as from `self`.
5. `mean` stays within `[lo, hi]`; more evidence narrows the interval; `lo`/`hi` match closed-form quantiles and honour `credibleMass`.
6. Invalid events (incl. impossible dates), invalid configs (each bound on both sides), future `t1` (incl. superseded events), unknown, cyclic, double or back-dated `supersedes` → explicit errors.
7. Output is deterministic for the same (events, config, now).
8. ≥ 90% branch coverage for the package.

## 9. Out of scope for v1

Prerequisite propagation between skills, FSRS scheduling, planner priority (T-205), and calibration (T-204).
