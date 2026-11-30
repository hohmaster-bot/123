# Package 43 report - cleanup: one mechanisms reference, docs merged and archived, code duplicates listed, the weapon qualification fix

Parts P1-P5; one section per part under each fixed heading. Owner away: choices not in RULES / UI_WISHES / the package
text are written as open questions (Q326 and later).

## Done
- P1 (the mechanisms reference, owner decision 1):
  - New Wp_claude/ARCH/mechanisms.md: 24 sections, each in ONE template (What | Data | Commands | Views | Numbers |
    Rules | Tests | Limits): AC ladder, AC cells and variants, effects and targets, rule constants as targets (const:),
    conditions, situational bonuses, rule switches, sources of a number, item activation tabs, qualification
    abilities (the state before P4), charges / usage / recharge, statuses and ticks, triggers and reminders, held by,
    catalog kinds / sources / Buy / Add / packs, training purchases, pools, rerolls, comfort per fight, the generic
    form engine, rest, injuries and pain, notes ("!" notes and the notebook), layout and themes data. Built from the
    module docstrings, the commands, the views (view contract) and RULES / ARCH; nothing invented, no rule changed.
  - CLAUDE.md "what to read": a row that sends any engine mechanism to mechanisms.md FIRST.
  - New check Wp_claude/tests/storage/test_doc_links.py: every link "mechanisms.md#<section>" in CLAUDE.md and the
    Wp_claude docs resolves to a heading of the reference; every section has the eight template lines; at least 20
    sections; a made-up broken link is caught.

## Tests and breaks
- P1: run_all: suites 142, passed 142, failed 0 (new suite storage/test_doc_links.py, 6 cases). break_check: no
  entry (docs only; the doc link check gets its break in P2, when RULES link to the reference). The UI suites
  regenerate the shots tests/ui_shots/journal_* and settings_* on every run (no visible change; committed as in
  earlier packages).

## Changes to old rules
- P1: none (a new ARCH file; CLAUDE.md one row).

## Assumptions
- P1: Q326 (which mechanisms are sections, the template order, the anchors = GitHub-style heading slugs; "notes" =
  the "!" layout notes and the narrative notebook).

## Open questions (ids)
- P1: new Q326.
