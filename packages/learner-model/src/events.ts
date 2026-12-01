import { InvariantError } from "@learning-os/shared";
import { OUTCOMES, SOURCES, type AttemptEvent } from "./types.js";

const ISO_INSTANT = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})$/;

/** Milliseconds since epoch for a valid ISO-8601 instant; throws otherwise. */
export function parseInstant(value: string, what: string): number {
  const ms = Date.parse(value);
  if (!ISO_INSTANT.test(value) || Number.isNaN(ms)) {
    throw new InvariantError(`${what}: not an ISO-8601 instant with a time zone: ${JSON.stringify(value)}`);
  }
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
    if (!byId.has(e.supersedes)) {
      throw new InvariantError(`event ${JSON.stringify(e.id)} supersedes unknown event ${JSON.stringify(e.supersedes)}`);
    }
    if (superseded.has(e.supersedes)) {
      throw new InvariantError(`event ${JSON.stringify(e.supersedes)} is superseded more than once`);
    }
    superseded.add(e.supersedes);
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
