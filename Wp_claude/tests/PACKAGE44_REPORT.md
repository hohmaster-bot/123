# Package 44 report - bulk-confirmed assumptions archived, Q117 / Q286 owner decisions, status damage dice, the derived_view split, the skill family sub-skill

Parts P1-P5; one section per part under each fixed heading. Owner away: choices not in RULES / UI_WISHES / the package
text are written as open questions (Q330 and later).

## Done
- P1 (archive the confirmed assumptions, owner decision 1):
  - 176 entries moved word for word from OPEN_QUESTIONS.md to the END of ARCH/questions_archive.md under the heading
    "Confirmed by the owner in bulk 2026-12-06 (may be revised on request)": the 174 "as is" ids of the package 43
    grouped table minus Q117 and Q286 (decided in P2), plus Q326-Q329. Each got one added line
    "status: confirmed in bulk"; Q152, Q206, Q268, Q269 got "status: obsolete, package 40".
  - OPEN_QUESTIONS.md keeps the 13 still open entries (Q102, Q105, Q117, Q150, Q286, Q303, Q309, Q313, Q314, Q315,
    Q317, Q321, Q323) and a one-line pointer to the archive heading.
  - CLAUDE.md: the archive is not read in normal work; an entry is found by id only when the owner asks.

## Tests and breaks
- P1: run_all: suites 145, passed 145, failed 0. break_check: no entry changed (docs only; none run).

## Changes to old rules
- P1: none (docs only).

## Assumptions
- P1: none new. The set moved = the ids of the package 43 grouped table (its 174) - Q117 - Q286 + Q326-Q329 = 176.

## Open questions (ids)
- P1: none new. OPEN_QUESTIONS.md size: before 57308 bytes, 189 entries; after P1 7159 bytes, 13 entries.
  ARCH/questions_archive.md: 5553 -> 61220 bytes.
