import { InvariantError } from "@learning-os/shared";
import { OUTCOMES, SOURCES, type AttemptEvent } from "./types.js";

const ISO_INSTANT = /^(\d{4})-(\d{2})-(\d{2})T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})$/;

/**
 * Milliseconds since epoch for a valid ISO-8601 instant; throws otherwise.
 * Impossible calendar dates (e.g. 2026-02-30) are rejected, not rolled over (spec §1.1).
 */
export function parseInstant(value: string, what: string): number {
  const m = ISO_INSTANT.exec(value);
  const ms = Date.parse(value);
  const bad = (): never => {
    throw new InvariantError(`${what}: not a valid ISO-8601 instant with a time zone: ${JSON.stringify(value)}`);
  };
  if (m === null || Number.isNaN(ms)) return bad();
  const [year, month, day] = [Number(m[1]), Number(m[2]), Number(m[3])];
  const daysInMonth = new Date(Date.UTC(year, month, 0)).getUTCDate();
  if (month < 1 || month > 12 || day < 1 || day > daysInMonth) return bad();
  return ms;
}

/** Spec §1.1: reject, never repair. */
export function validateEvent(e: AttemptEvent): void {
  const fail = (why: string): never => {
    throw new InvariantError(`event ${JSON.stringify(e.id)}: ${why}`);
  };
  if (e.id.trim() === "") fail("id must be non-empty");
  if (e.skillIds.length === 0) fail("skillIds must not be empty");
  if (e.skillIds.some((s) => s.trim() === "")) fail("skillIds must not contain empty ids");
  if (!(Number.isInteger(e.level) && e.level >= 1 && e.level <= 5)) fail("level must be an integer 1–5");
  if (!(OUTCOMES as readonly string[]).includes(e.outcome)) fail(`unknown outcome ${JSON.stringify(e.outcome)}`);
  if (!(SOURCES as readonly string[]).includes(e.source)) fail(`unknown source ${JSON.stringify(e.source)}`);
  parseInstant(e.t1, `event ${JSON.stringify(e.id)} t1`);
  if (e.supersedes === e.id) fail("must not supersede itself");
}

/** A counted event plus the instant used for its weight: the original attempt's t1 (spec §1.2). */
export interface CountedEvent {
  readonly event: AttemptEvent;
  readonly attemptMs: number;
}

/**
 * Spec §1.2: returns the events that count, after applying corrections.
 * Duplicate ids, unknown targets, cycles, double corrections, corrections dated before their
 * target, and any event (counted or not) after `nowMs` are errors.
 */
export function countedEvents(events: readonly AttemptEvent[], nowMs: number): CountedEvent[] {
  const kept = effectiveEvents(events);
  const byId = new Map(events.map((e) => [e.id, e]));
  for (const e of events) {
    if (parseInstant(e.t1, `event ${JSON.stringify(e.id)} t1`) > nowMs) {
      throw new InvariantError(`event ${JSON.stringify(e.id)} ends after now (${e.t1})`);
    }
  }
  return kept.map((e) => {
    // effectiveEvents has already proven every chain finite and every target present.
    let root = e;
    for (let next = byId.get(root.supersedes ?? ""); next !== undefined; next = byId.get(root.supersedes ?? "")) {
      root = next;
    }
    return { event: e, attemptMs: parseInstant(root.t1, `event ${JSON.stringify(root.id)} t1`) };
  });
}

/**
 * Spec §1.2: returns the events that count, after applying corrections.
 * Duplicate ids, unknown targets and cycles are errors.
 */
export function effectiveEvents(events: readonly AttemptEvent[]): AttemptEvent[] {
  const byId = new Map<string, AttemptEvent>();
  for (const e of events) {
    validateEvent(e);
    if (byId.has(e.id)) throw new InvariantError(`duplicate event id ${JSON.stringify(e.id)}`);
    byId.set(e.id, e);
  }
  const superseded = new Set<string>();
  for (const e of events) {
    if (e.supersedes === undefined) continue;
    const target = byId.get(e.supersedes);
    if (target === undefined) {
      throw new InvariantError(`event ${JSON.stringify(e.id)} supersedes unknown event ${JSON.stringify(e.supersedes)}`);
    }
    if (superseded.has(e.supersedes)) {
      throw new InvariantError(`event ${JSON.stringify(e.supersedes)} is superseded more than once`);
    }
    superseded.add(e.supersedes);
    if (parseInstant(e.t1, "t1") < parseInstant(target.t1, "t1")) {
      throw new InvariantError(`event ${JSON.stringify(e.id)} corrects ${JSON.stringify(e.supersedes)} but is dated before it`);
    }
  }
  for (const e of events) {
    const seen = new Set<string>([e.id]);
    let cur = e.supersedes;
    while (cur !== undefined) {
      if (seen.has(cur)) throw new InvariantError(`supersedes cycle through event ${JSON.stringify(cur)}`);
      seen.add(cur);
      cur = byId.get(cur)?.supersedes;
    }
  }
  return events.filter((e) => !superseded.has(e.id));
}
