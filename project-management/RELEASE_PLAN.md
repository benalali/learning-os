# RELEASE_PLAN

**Purpose:** how and when anything reaches a user, the versioning scheme, and the release checklist. Nothing is released or deployed publicly without explicit founder authorization.

## Versioning

- Semantic versioning per deployable: `artifact-vX.Y.Z`, `web-vX.Y.Z`, `core-vX.Y.Z`.
- Each release has notes in `CHANGELOG.md` and a Gate D record in `.claude/audits/release-reviews/`.

## Planned releases

| Release | Content | Audience | Target | Gate |
|---|---|---|---|---|
| ~~artifact-v1.1…v1.6~~ | Not planned: the artifact is kept as is (ADR-011, DE-0012) | — | — | — |
| artifact-v1.1 | Double-count fix, real timer | Founder only | Dec 4 | Gate A ×2 + mini Gate D |
| artifact-v1.2 | Physics midterm simulation pack | Founder | Dec 8 | Gate D |
| artifact-v1.3 | Mistake book + checklist | Founder | Dec 12 | Gate D |
| artifact-v1.4–1.6 | Missing units, final-exam modes | Founder | Jan | Gate D |
| core-v0.1 | content-schema, learner-model, eval-harness | Internal | Jan | Gate C (Phase 2) |
| web-v0.1 | Platform MVP | Founder | Apr | Gate C + D |
| web-v0.2 | Closed pilot | 5–20 learners | Apr–Jun | Gate D + privacy + content rights |

## Release checklist (Gate D)

1. Target commit SHA recorded; CI green on that SHA.
2. Audit approvals reference that SHA (approval of an earlier SHA is void if code changed).
3. Known issues listed; no open Critical/High findings.
4. Data migration reviewed; backup taken and restore tested.
5. Rollback path documented (artifact: republish previous version; web: previous deployment + DB restore point).
6. Founder authorization recorded for any publish/deploy.
