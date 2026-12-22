# Roadmap
Current: Phase 5 (UI): Classic is a RELEASE CANDIDATE (package 62; the owner declares v1.0); Phases 0-3 done (moved word for word to archive/roadmap_done.md, package 51). Last finished package and what is next: STATUS.md.
Finished-package history: ARCH/history.md.

## Phases 0-3 (done)
Setup, rules, core, nodes without visuals: done (package 23). The text, with the old "Class system (future)" note
(superseded: the class catalog is built, packages 25 / 45 / 51), is in archive/roadmap_done.md.

## Ideas and UI-layer plans (package 10, not built)
- "What is worn" tab with item pictures (idea only).
- Icon registry for the UI: every button / slot / spell has an icon id; a file path is resolved by id; the user can
  override it; a placeholder when missing. Ready icon packs (e.g. game-icons.net: check the license, CC BY needs
  attribution) and AI-drawn icons both go through the registry.
- Library policy: libraries only in the UI layer, always behind a thin adapter, versions pinned; before writing
  something from scratch run a spike to check whether a ready library fits; license check; a THIRD_PARTY_LICENSES
  file at release. Candidates: PySide6-QtAds (docking panels, LGPL 2.1); a theme library only as a pattern for our
  own QSS theme system; qtawesome (icon placeholders, check icon-set licenses); pytest-qt (UI tests).
- Overlay (inside Lite, D20): plain Qt window flags and a global hotkey, tested in the Phase 4 spike. It is not shown over exclusive
  fullscreen, only over windowed / borderless games.

## Phase 4 - Lite (overlay) spike
PySide6: click-through, always-on-top, global hotkey, tray, multi-monitor. The overlay is part of Lite (D20).

## Phase 5 - UI
Exactly two modes: Classic and Lite (D20; no split mode). Sheet (Classic), then Lite panels (the overlay), then editors
(see `UI_WISHES.md`), incl. pain editor and morale scale editor. RU / EN switch (D4). Delete tkinter.
Binding spec: `UI_WISHES.md` "Classic screen v2" (package 29, D31); the core gaps per block: `Wp_claude/archive/ui_gaps.md`.
Step 0 DONE (packages 30, 31): the core is ready for the screen (every row of Wp_claude/archive/ui_gaps.md built).
Steps 0-8 and packages 32-47: DONE (the per-package lines moved word for word to archive/roadmap_done.md; the
package summaries: ARCH/history.md).
Future items (owner, package 42; NOT built):
  - Spell database (owner decision 2; UI_WISHES 13c): a spell base for all classes adapted to the system (catalog
    kind spells, filters by circle and by class: "all base spells of circle 1"), reworked for our actions; English
    texts for now (a Russian open base may be found later); source: an open OGL dataset (Pathfinder 1e Core Rulebook,
    d20pfsrd / Archives of Nethys data, GitHub JSON / CSV) converted and filtered by a script, not page by page. The
    spells kind, the Spells tab and the field filters of package 42 are generic: the base only adds data.
Steps in order (each a package); next = Lite (Phase 5, after the owner's look at Classic):
  1. [DONE, package 32] Window shell + the three shipped themes (dark default, light, grey-blue), the Session wiring, one-time hints
     storage (hints_seen, hints_off).
  1b. [DONE, package 35 P3] Theme editor and background: every screen colour a token (the missing tokens of Wp_claude/archive/ui_gaps.md "Themes"), live
     preview, copy / reset to shipped, follow the system, the 4.5:1 contrast warning, an own background picture with
     dimming and the readable overlay.
  2. [DONE, package 33] Resources: horizontal tubes (glass / flat), the value editor, adjust_value, temp HP strip, pools (3 large),
     custom buttons through Session.run_quick, resource style / colour / size settings.
  3. [DONE, package 34] Parameters block and AC block (the experience strip is done: packages 32, 33): cell sources view, attack_melee / attack_ranged (Q198), load limits in
     items.weight, shield_side and cell lines in defense, ac_cell labels.
  5. [DONE, package 34] Statuses, favourites (char setting favorites), reminders view; the combat tab (actions / reaction squares,
     quick access grid with quick_view, quick_cells / quick_columns).
  6. [DONE, package 35 P2] Bottom strip (+ a second strip: profile field strips); the Journal and Settings tabs.
  7. [DONE, package 35 P2 / P4; Race and Class placeholders] Tabs: Journal, Skills, Feats, Race, Class (class / race views), Injuries, Drives, Inventory / Doll, Training,
     Rest, Catalogs, Settings; expand to full screen without touching the profile.
  8. [DONE, package 35 P5] Layout editor: grid snap, resize, profiles, the three validation warnings, profile_reset.
  9. [CORE DONE, package 48] Summons (RULES/summons.md): the creature cards, templates, lifetime, companions as data,
     commands and the view summons; the windows (Classic tab "Призывы" + card window, Lite small window) are next,
     sketch and variants: ARCH/summons_ui_memo.md.
  10. [DONE, package 49] Owner decisions on the 3 built classes (actives with a hover D-C3, the field mark kinds,
     professionalism BY NUMBER packs, the tower base buff items) + the logic audit Wp_claude/tests/AUDIT_49.md.
  11. Next package: the classes Рейнджер, Скаут, Механик by ARCH/class_playbook.md (the Механик constructs and the
     Рейнджер animal as summons data).
  12. [DONE, package 50] The player walkthrough through the window (tests/WALKTHROUGH_50.md, CATALOG_SWEEP_50.md,
     SOURCES_50.md, GAPS_50.md); proposed packages from GAPS_50 (blockers first):
     [DONE, package 51] P51 Character creation and cast: Character > New (Q376), the sheet form G1 / class numbers from the class (Q380),
       the level 1 HP roll (G2), the ability choice (G3), the cast button with the spell hover numbers (G4), the
       learn-spell sources (Q377; the book discount still open), the choice window after a pack, close asks (Q379),
       the status dice field (Q378), DESIGN.md, the docs diet (WALKTHROUGH_51.md, PACKAGE51_REPORT.md).
     P52 DONE (package 52, PACKAGE52_REPORT.md). The Class tab (G5): abilities, professionalism number, the tower line and the base (items at the base,
       used X of Y, Sources of base slots), undoing a class / pack.
     Package 53 DONE (owner text "SPELLS: DATABASE, LIST, CAST, EDIT, UPGRADES", PACKAGE53_REPORT.md): the classic
       spell catalog (2905 OGL spells), the spell list tab (filters, Cast / Edit / Upgrades on the row, the card
       hover), Q383 (the focus armor) and Q382 (the race stat pick) fixed. The roadmap P53 below is still to do.
     [DONE, package 58, PACKAGE58_REPORT.md] P53 Combat and tabs details: pressure (morale scale) control, injury heal, add an item in the
       Inventory, skills Remove / Sources, the attack list (view attacks), maneuvers, trigger notes, training reasons.
     [DONE, package 59, PACKAGE59_REPORT.md] P54 Sources and hovers: load / CMB / race ability / class rows name their
       record, hovers of parameters and resources, the base slots Sources, the defense line (DR, resistances, SR, iterative,
       stance), the view contract marks views without a window.
     [DONE, package 60, PACKAGE60_REPORT.md] The Russian interface (owner 2026-12-10: spells are not translated): every
       ru / en key filled, the glossary words, refusals with names and numbers, Russian names of the shipped non-spell
       entries (English in name_en), enforcement tests, Russian screenshots with the cut-off places fixed.
     [DONE, package 61, PACKAGE61_REPORT.md] Rules sync with the owner's answers on the old rule documents
       (2026-12-10): comfort max 10, spirit max (level + Cha mod) x 5, the heavy load armor penalty (and the dodge cap
       and -10 ft from the light threshold), ability damage / drain lowers the balance, the rule document buttons of
       the Injuries, combat and Inventory tabs; checks: base slots, parry, attention, caster level.
     [DONE, package 62, PACKAGE62_REPORT.md] The full check of Classic: ability damage / drain in play (HP button,
       the tab «Характеристики», the stats line, the Injuries section), the walkthrough (WALKTHROUGH_62.md), every
       button (BUTTON_SWEEP_62.md), fixes (entry codes, short rest options, Russian theme and skill names),
       QUESTIONS_RC.md.
     [DONE, package 63, PACKAGE63_REPORT.md] The owner answers to QUESTIONS_RC.md (2026-12-14): ability damage /
       drain past the balance -> ОТ and pain (Q440), the heavy load -2 only on Сил / Лов skills (Q441), the short
       rest options once each but the heal (Q446), round statuses end at the long rest (Q444, field «Не снимается
       длинным отдыхом»), the zero parts in Sources (Q449), the state below 0 HP in play (Q426); Q450-Q453.
     [DONE, package 64, PACKAGE64_REPORT.md] The owner answers 2026-12-15: HP dropping below 0 asks «При смерти» /
       «Без сознания» at once, no answer -> dying (Q453 changed); the Journal tab in Russian (Q448); Q454-Q456.
     Classic: RELEASE CANDIDATE (package 62). The owner declares v1.0 ("версия 1.0 будет, когда я решу, что мы
       готовы"); nothing is called v1.0 before that.

## Design system (the owner, 2026-12-15): Wp_claude/UI/DESIGN_SYSTEM.md section 15, each stage = a package
- 0 inventory, 1 wireframes: DONE in packages 65 and 66 (UI/INVENTORY.md, UI/WIREFRAMES.md, the owner's answers in
  UI/DESIGN_DECISIONS_2026-12-15.md, the item tabs in UI/TABS_INVENTORY.md); the read-only character sheet of stage 4 is
  already REAL (package 66, menu View, F2; its PDF is not). Stage 2 (tokens, themes, states, settings): DONE in package 67
  (UI/DESIGN_ADDENDUM_1.md). Next: stage 3 (component gallery), after the owner looks at the pictures ds_look_*.
- Separate packages the owner named (2026-12-15): the design of the statuses (Q457). DONE in package 68: "any source can
  add a resource and its actions to the column", the staff button (Q467), the player's own counters (Q464), L3, L5. DONE
  in package 69: the item tabs, money, food (RULES/items_tabs.md); later: the prices of the items (Q489), dragging (Q475).
- 3 component gallery (the owner looks) -> 4 the Fullscreen mode from
  wp/ui/layout_spec.py, the character sheet and its PDF -> 5 damage window (done, 73), quick access (done, 74), icons (rings: dropped, 75) -> 6 Lite (part 1 done, 75; part 2 done, 76: the pages and their editor).
- Section 13 (rules, separate packages): L1 mixed damage done (73), L2 done (73), L3 done (68), L4 done (65).

## После выпуска (after the release; not in the release candidate)
- Shared catalog from spreadsheets (Claude design): one stable ID per catalog entry, read-only links, a dated JSON
  snapshot download; no quirks; spells only as small author modules.
- The site «Предметы» inbox: record format board/main/items/{id} with k, n, ds, lv, ml, wt, bs, ty, cu, code, src,
  fr, ref, ts, got, gts, gby.
- Summons windows.
- Lite (the overlay, Phase 4).
- Settings simplification.
- Classes Рейнджер / Скаут / Механик.
- Multiclass.
- Russian texts of the race abilities (Q436).
- The main window wider than 1280 px.
- From the package 62 check: the item professionalism requirement (Q374), the rule_refused detail (Q438). (The zero
  parts in Sources (Q449) and the state below 0 HP (Q426): done in package 63; the Russian journal (Q448): package 64.)

- 1.2: github.com/Sirs0ri/deck20, a browser extension with a local server that writes into the chat
  (the owner, package 79b: sending a roll straight into Roll20; not built).

## Phase 6 - release v1.0
Archive old docs, final cleanup.
