# HARNESS STATE — harness-kit

## Last run

- 2026-12-21 — KIT-RELEASE-027 merged (#34, 47f6dca) and PASS on David's decision; review 3 (fresh context) returned ship; publish-verify --merged ok; v2.7.0 tag next (human)
- 2026-12-20 — KIT-RELEASE-027: review 1 changes (amendment 1: full assignment, e03, CHANGELOG corrections; RED 1/3, GREEN 299/299); review 2 changes (amendment 2: real test plan and claim, upgrade steps for PASS entries; RED 2/3); review 3 next
- 2026-12-20 — KIT-RELEASE-027 (slice 8, lean release) approved by David; RED 0/2 (no e2e helper); e2e, CHANGELOG, v2.7; fresh-context review next; PENDING_REVIEW
- 2026-12-20 — KIT-WORKFLOW-003C merged (#33, ea4d919) and PASS on David's decision; publish-verify --merged ok
- 2026-12-20 — KIT-WORKFLOW-003C: review 4 changes; amendment 5 (David, option A) took publish-patch.sh out of v2.7; GREEN 296/296 four ways; review 5 next
- 2026-12-20 — KIT-WORKFLOW-003C: review 3 changes; amendment 4 (David) fixed R1–R6; GREEN 316/316 four ways; review 4 next
- 2026-12-20 — KIT-WORKFLOW-003C: review 2 changes; amendment 3 (option A, David) and amendment 2 approved; GREEN 312/312 four ways (amendment 3); review 3 next. KIT-WORKFLOW-003D deferred to v2.8; KIT-RELEASE-027 kept lean
- 2026-12-20 — KIT-WORKFLOW-003C: review 1 changes; amendment 1 (David) fixed R1–R13 test-first; GREEN 309/309 four ways; review 2 next
- 2026-12-20 — KIT-WORKFLOW-003C: BASELINE 270/270, RED 0/24, GREEN 294/294 four ways; fresh-context review next; PENDING_REVIEW
- 2026-12-20 — KIT-WORKFLOW-003C approved by David (D1–D4 as proposed)
- 2026-12-20 — KIT-WORKFLOW-003B merged (#32, ff00f03) and PASS on David's decision; review 3 (fresh context) returned ship
- 2026-12-19 — KIT-WORKFLOW-003B: BASELINE 227/227, RED 1/20, GREEN 270/270; fresh-context reviews 1 and 2 returned changes, fixed; PENDING_REVIEW (review 3 then returned ship)
- 2026-12-19 — KIT-ONBOARD-027B merged (#31, c953fe6) and PASS on David's decision
- 2026-12-19 — KIT-ONBOARD-027B: BASELINE 208/208, RED 3/19, GREEN 227/227; strict gate green with --run-verify --prove; self-reviewed; PENDING_REVIEW
- 2026-12-19 — KIT-ONBOARD-027A merged (#30, bc0fe5a) and PASS on David's decision; v2.7-rc milestone reached (tag is David's)
- 2026-12-19 — KIT-ONBOARD-027A: BASELINE 183/183, RED 4/25, GREEN 208/208; strict gate green with --run-verify --prove; self-reviewed; PENDING_REVIEW
- 2026-12-19 — KIT-WORKFLOW-003A2b merged (#29, cc0ebfe) and PASS on David's decision; slice 7 split into 027A + 027B (D1)
- 2026-12-19 — KIT-WORKFLOW-003A2b: BASELINE 156/156, RED 3/27, GREEN 183/183; strict gate green with --run-verify --prove; self-reviewed; PENDING_REVIEW
- 2026-12-19 — KIT-WORKFLOW-003A2a merged (#28, 39ad5c3) and PASS on David's decision
- 2026-12-19 — KIT-WORKFLOW-003A2a: BASELINE 125/125, RED 1/30, GREEN 156/156; strict gate green with --run-verify --prove; self-reviewed; PENDING_REVIEW
- 2026-12-19 — KIT-GATES-003 merged (#27, 4baaea4); KIT-WORKFLOW-003A1c and KIT-GATES-003 PASS on David's decision; slice 3 split into A2a + A2b (D1)
- 2026-12-19 — KIT-GATES-003 (F1, F4, F6): BASELINE 112/112, RED 3/15, GREEN 125/125; strict gate green with --run-verify; self-reviewed; PENDING_REVIEW
- 2026-12-19 — KIT-WORKFLOW-003A1c merged (#26, 99bd37f); awaiting David's PASS
- 2026-12-19 — KIT-WORKFLOW-003A1c: BASELINE 76/76, RED 1/32, GREEN 112/112; strict gate green with --run-verify; self-reviewed; PENDING_REVIEW
- 2026-12-19 — KIT-TEST-001 merged (#25, 8b2de03) and PASS on David's decision; ledger split into FEATURES.json + FEATURES.archive.json
- 2026-12-19 — KIT-TEST-001: BASELINE 51/51, RED 0/22, GREEN 76/76; strict gate green; self-reviewed; PENDING_REVIEW
- 2026-12-19 — KIT-WORKFLOW-003A1b merged (#24, 20afcb0) and PASS on David's decision
- 2026-12-19 — KIT-WORKFLOW-003A1b: BASELINE 36/36, RED 14/15, GREEN 51/51; strict gate green; self-reviewed; PENDING_REVIEW
- 2026-12-19 — KIT-WORKFLOW-003A1a merged (#23, 0bba478) and PASS on David's decision; macOS CI confirmed (review R6 resolved)

## Current contract

- **Feature ID:** KIT-RELEASE-027
- **Path:** `docs/harness/contracts/KIT-RELEASE-027.md`
- **Profile:** service
- **Status:** PASS (2026-12-21)

## Current branch

- **Feature branch:** chore/kit-release-027-pass (bookkeeping only)
- **Confirmed by human:** proposed 2026-12-21, awaiting David

## Human-attention inbox

- Turn on "Require review from Code Owners" for master (review finding R1)
- Tag v2.7.0-rc.1 at bc0fe5a when ready (human-only)
- Tag v2.7.0 at 47f6dca (human-only)
