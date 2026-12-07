# Roadmap
Current: Phase 3 done (rules core, model, data, settings, session layer); next Phase 4-5 (overlay, UI). Last finished package and what is next: STATUS.md.
Finished-package history: ARCH/history.md.

## Phase 0 - setup
- [x] Branch `Rework`.
- [x] `Wp_claude/` skeleton and `CLAUDE.md` in `Rework`.
- [x] Owner rules in `Wp_claude/RULES/` (+ `UI_WISHES.md`).
- [x] Baseline tests from RULES examples: `Wp_claude/tests/test_rules_baseline.py`, results in `tests/BASELINE_REPORT.md`.
- [x] `.gitignore` (`characters/`, `__pycache__/`).
- [x] Legacy `_check.py` checked: fails on a broken formula; only the schema check is dead (see GOTCHAS).
- [x] Owner approved decisions D2-D19 (all A).

## Phase 1 - rules (owner + Claude, one domain at a time)
- [x] Rules written in `RULES/` for all domains (see `RULES/index.md`), numeric examples are tests.
- [x] Rules written, incl. stats, training, crafting, doll.
- [x] Rules written, no open questions.

## Phase 2 - core
Test runner that can fail (done: baseline script). Golden tests from RULES. Fix core bugs. Split core into modules (D9).

## Phase 3 - nodes without visuals
PHASE 3 DONE (package 23): session layer (D25, ARCH/app_layer.md), view contract (ARCH/view_contract.md), read
cache and perf budgets, AC zones as data. What is left (owner, package 23):
  1. Independent review 5 (RULES_PACK.md): DONE; its fixes are package 27.
  2. Overlay prototype (Phase 4) - needs the owner's screen drawings A1, A2.
  3. The UI (Phase 5).
  PDF export is NOT built (not in RULES; no package asked for it).
- Package 27 done: fixes of review 5 (input checks by declared types, file and constant limits, topics test, undo
  keeps settings and journal, journal modes with a history archive, D29).
- Package 24 done: hands with sides, AC cell variants and defence settings as data, doll layout data (D26).
- Package 25 done: undo / redo, class system v0 (data, one class), drives with level notes and principles,
  hidden item properties (Q109), the stored-only picks as flags, spell damage as data (D27).
- Package 26 done: actions as a resource, flask bars, experience log and level history, the Classic screen v1
  description (UI_WISHES.md; the owner's sketches go to UI/sketches/).
- What is left: independent review 5; overlay prototype (needs the owner's drawings); the UI; PDF export with Qt in
  the UI phase (QPdfWriter). Not built: multiclass, reverting an arbitrary journal line (undo / redo is the session
  stack), mechanics of the stored-only picks (they are flags), dice rolling (never, by design; the one exception,
  the status damage dice, is built in package 44, D44).
Commands (D5), stable ids (D7), persistence (D11), settings split (D13), effects (D14-D17), catalogs contract, i18n (D4: RU / EN switch, wp/i18n/ru.json and en.json, refusal reason ids as keys; Russian only
until then), theme, panel registry.
- Before Phase 4: the owner sends screen drawings with labels (A1, A2...), Claude turns them into screen descriptions.
- UI note (maneuvers): show only name, cost and numbers by default; everything else (description, tags, effects,
  source, notes) in a collapsed details area, so the interface is not cluttered. Stances get their own visual element.
- Owner goal: FULL control over bonuses and rules through settings. For now every NEW rule constant or switch goes into
  Character.rules_settings (data) instead of code.
- What is left after package 17 (owner, package 17):
  1. Phase 3 remainder: Russian texts in wp/i18n/ru.json (owner, TRANSLATION_TODO.md); a status catalog (buffs.md).
     Done: settings (19), rule constants (20), i18n files, themes, panel registry (21).
  2. AC zones: built as data in package 23 from the draft (Q154-Q157); the full table can replace the data.
  3. Phase 4 Lite (overlay) spike, Phase 5 UI (two modes: Classic and Lite, D20), Phase 6 release.
  4. Class system later (below).
- Q122 CLOSED (owner, package 17; XP changed in package 26: a log with notes, no threshold): money is narrative; there is no "start session" or "end session" button,
  only the end of cycle. Not built on purpose.
- Rule exists, no code yet: weapon picks without a numeric effect that are not once-per-combat (one attack per turn
  without the [attack] tag, ignore the first vulnerability, ignore 20% cover) are stored only; what an item
  qualification unlocks (Q109); principles, PDF export, journal revert (not in RULES yet).

## Class system (future, Q61; not built)
- No multiclass. A class has flags for BAB growth and stat growth, and a good or poor progression per save
  (good grows to 12, poor to 6 by level 20).
- PF-like defaults (ASSUMPTION, to confirm when built): good save = 2 + level / 2, poor save = level / 3 (rounded down).
- Until then base saves and BAB are typed by hand.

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
Binding spec: `UI_WISHES.md` "Classic screen v2" (package 29, D31); the core gaps per block: `ARCH/ui_gaps.md`.
Step 0 DONE (packages 30, 31): the core is ready for the screen (every row of ARCH/ui_gaps.md built).
Step 1 DONE (package 32): the window shell (python run_wp.py), regions from the profile, the three themes live,
RU / EN, scale, the first-run hint, the experience strip and the identity block with real data (D32).
Step 2 DONE (package 33): the resources block (tubes, value editor, temp HP strip, pools, own buttons), the level-up
button with the 1000 xp cost (owner), the font settings (D33).
Step 3 DONE (package 34 part 1): the Sources view and dialog for every number (editor mode), the Parameters block,
the AC block, the small-window steps (D34).
Step 5 DONE (package 34 part 2): statuses / favourites / reminders blocks, the tab bar and the combat tab.
Package 35 P1: fixes of the owner review (Zero initiative, squares one by one, Sources zero rows, dialog sizes, the
wrapping tab bar, the AC audit, the no-sources hint, own temp HP). Step 6 DONE (package 35 P2): the bottom strip, the
Journal and Settings tabs. Step 1b DONE (package 35 P3): the theme editor and the background picture.
Step 7 DONE (package 35 P4): the content tabs (Race and Class stay placeholders).
Step 8 DONE (package 35 P5): the Classic layout editor.
Package 36: owner fixes, the engine D35 (RULES/races.md), races in the character and the 12 races as data.
Package 37: universal mechanisms (D36: const:<id> targets, catalog trainings, links both ways) and the 12 races done properly.
Package 38: token rules, Toughness / Endurance, Wall of Bones, comfort per fight, rerolls (the Rerolls block), the "!"
notes of the layout, the effect editor (D37).
Package 39: catalog sources and the two filters, race abilities as catalog entries, Buy / Add of any entry (D38), the
notes menu item, Banner of Blood, the UI audit (tests/PACKAGE39_REPORT.md: what works, what cannot be edited yet).
Package 40: comfort in the resources block, the catalog of single entries, ready packs and the free race name (D39),
Remove in the editor mode, several player catalog files. Next (package 41, owner): the sheet editor and "edit
anything", then Lite, classes / class level packs, weapon groups.
Package 41: "edit anything": the generic data-driven form editor (D40), the sheet editor, taken records, catalog
entries (edit / new / duplicate / delete / reset / import / export), rule constants, pools / attacks / maneuvers, the
training purchase row. Next: Lite, classes / class level packs, weapon groups (owner).
Package 42: "edit anything" finished (D42): list / table fields in the forms, the skill form, the character name apart
from the file name, the structured training purchases, weapons / armor / spells taken from the catalog, the Spells tab
and the catalog field filters; the dice rule (D41). Next: Lite, classes / class level packs, weapon groups (owner).
Package 43: cleanup (D43): the mechanisms reference ARCH/mechanisms.md (read it first), the rules archive
ARCH/rules_archive.md, the "as is" assumptions grouped for a bulk confirmation, a code cleanup table, the weapon
qualification abilities by level (decision 3). Next: classes / class level packs, Lite, weapon groups (owner).
Cleanup suggestions not done (PACKAGE43_REPORT.md "Code cleanup table"): one items.worn() for every "worn or held"
check; one recharge table for usage / rerolls / pools / status charges; split app/session.py (462) before its next
change (model/derived_view.py was split in package 44: model/item_view.py).
Package 44: the bulk confirmation of the "as is" assumptions (archived), the derived_view split, base buffs (Q117),
Heavy swing / Dragon tail until the next turn (Q286, refresh on reuse), the status damage dice (D44), the skill family
sub-skill on Add / Buy. Next: classes / class level packs, Lite, weapon groups (owner).
Package 45: the owner answers (Q330, Q105, Q309 ...), the class catalog (D-C1 / D-C2, RULES/classes.md): Koldun,
Volshebnik, Otstupnik abilities of levels 1-6, class level packs, choice group warnings. Next: the other class texts
(Reindzher, Skaut, Mekhanik: not pasted yet), a class tab in the UI for the view class, Lite, weapon groups (owner).
Package 46: the class options cut into single abilities + one pack per option (owner Q342), no class skills /
proficiency / skill points (Q337), the tower +0 / +2 / +4 (Q339); the catalog search by name, the types as tabs with
their own filters (data), the module field (Classic / Godbound / Ranniag). Next: package 47 the module MECHANICS
(Godbound mana casting, Ranniag wear / exhaustion), the other class texts, a class tab, Lite.
Package 47: the tower +0 / +4 / +6; the rule sets (catalog tab Mechanics: Classic / Godbound / Ranniag, data,
RULES/modules.md, editor-only switch, nothing converted); the owner's character Klementin built through the commands
(tests/characters). Next: the owner on Q345-Q357, the other class texts, a class tab, Lite, the pursuit counter.
Future items (owner, package 42; NOT built):
  - Spell database (owner decision 2; UI_WISHES 13c): a spell base for all classes adapted to the system (catalog
    kind spells, filters by circle and by class: "all base spells of circle 1"), reworked for our actions; English
    texts for now (a Russian open base may be found later); source: an open OGL dataset (Pathfinder 1e Core Rulebook,
    d20pfsrd / Archives of Nethys data, GitHub JSON / CSV) converted and filtered by a script, not page by page. The
    spells kind, the Spells tab and the field filters of package 42 are generic: the base only adds data.
Steps in order (each a package); next = Lite (Phase 5, after the owner's look at Classic):
  1. [DONE, package 32] Window shell + the three shipped themes (dark default, light, grey-blue), the Session wiring, one-time hints
     storage (hints_seen, hints_off).
  1b. [DONE, package 35 P3] Theme editor and background: every screen colour a token (the missing tokens of ARCH/ui_gaps.md "Themes"), live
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
     P51 Character creation and cast: Character > New (Q376), the sheet form G1 / class numbers from the class (Q380),
       the level 1 HP roll (G2), the ability choice (G3), the cast button with the spell hover numbers (G4), the
       learn-spell sources and discount (Q377), choice warnings after a pack, close asks (Q379).
     P52 The Class tab (G5): abilities, professionalism number, the tower line and the base (items at the base,
       used X of Y, Sources of base slots), undoing a class / pack.
     P53 Combat and tabs details: pressure (morale scale) control, dice ticks (Q378), injury heal, add an item in the
       Inventory, skills Remove / Sources, the attack list (view attacks), maneuvers, trigger notes, training reasons.
     P54 Sources and hovers: load / CMB / race ability / class rows name their record, hovers of parameters and
       resources, the view contract marks views without a window.

## Phase 6 - release v1.0
Archive old docs, final cleanup.
