# ERD-ASIS — <repo>: as-is

> ONBOARD O3. What the repo **is**, learned from its code and docs before any change. New work adds
> slices to this ERD by amendment. Every rule below quotes the file it came from: gate check 23
> fails a quote that isn't in its source. A rule you can't quote goes under Open questions.
> Precedence (ERD-KIT-027 CON-12): these rules override the kit's coding defaults unless the human
> says otherwise; the kit's CON-13 controls don't bend.

**Repo:** <name> @ `<sha>` · **Detected:** `docs/harness/onboard/DETECTED.md` · **Baseline:** `docs/harness/onboard/BASELINE.md`

## Architecture

<Components and how they talk; each named with its path. From the code, not from memory.>

## Structure

| Path | What lives there |
|---|---|
| `<src/>` | <…> |

## Commands

| Purpose | Command | Source |
|---|---|---|
| test | `<npm test>` | `<package.json:7>` |

## Test layout

<Where tests live, how they are named, what they use for doubles (fakes, real DB, mocks).>

## Constraints and Rules

| CON | Rule | Source | Quote |
|---|---|---|---|
| CON-1 | <tests live next to the code> | `<CONTRIBUTING.md>` | <exact text from the source> |

## Divergences from kit defaults

> One row per kit default the repo's AGENTS.md `tests` block overrides (gate check 24).

| Kit default | Repo | Source |
|---|---|---|
| roots | <src (colocated specs)> | <CON-1> |

## Open questions

- <a convention seen in the code but not written down anywhere: ask the human>
