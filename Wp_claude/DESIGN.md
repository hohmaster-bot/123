# WipeFinder: design principles (package 51)

One page with the rules every change must keep. Each principle names its source (owner rule / decision); the
details live there, not here. If a change breaks a principle, it is a bug or an open question, never a quiet choice.

## 1. Sources by design
- Every change of the sheet has a concrete source: race, class, item, quirk, injury, status ... The change lives IN
  that source, "ПО ДИЗАЙНУ" (D-SRC, owner package 50).
- Temporary changes create a status (buff) when applied; permanent bonuses are just counted; an on / off ability is a
  buff that works under conditions (D-SRC2).
- The Sources window of a number names those sources (D34). A loose number "in the sheet" with no source is a gap.
- Where: RULES/catalog.md "Sources by design", ARCH/decisions.md D14, D34; example: the class numbers (Q380:
  "Мана — это источник из класса ...") live in the class record, Sources show "Волшебник".

## 2. The program does not roll or decide outcomes
- The player rolls; the program asks the result (a failure chance, a save, a level HP roll) and applies it.
- One exception: the damage dice of a status (bleeding 1d4) are rolled by the program at the zero-initiative tick and
  written to the journal (D41, D44, owner Q378).
- No automatic attacks, no automatic saves, no automatic choices for the player.
- Where: ARCH/decisions.md D41 / D44, RULES/combat.md "Status damage dice".

## 3. Everything is data
- Game numbers: wp/rules_data/constants.json, read through rd.ref / rd.const (D23); a character may override any
  constant (rules_settings).
- Catalog entries, packs, forms, purchases, panels, themes, texts: JSON data (D21, D38-D40, D24).
- Code holds mechanisms, not content: no class, race or weapon name in code (game-module neutrality, package 35).
- Where: ARCH/constants.md, ARCH/decisions.md D21 / D23 / D40, RULES/catalog.md.

## 4. Warn, never block
- Choices of a class (groups, picks, levels, needs), professionalism numbers, a professionalism spell with none left
  (Q377), reminders of drives: the program warns, the GM decides (RULES/classes.md "Owner decisions", D30).
- A refusal is only for an impossible state (no such entry, a spell above the mana level), with a reason text in
  Russian. THE OWNER'S EXCEPTION (package 54, decision 2; the package 53 "warn and spend to 0" reverted): "Если маны
  не хватает, каст невозможно использовать. Должно писать «не хватает маны»." A cast with too little mana / no slot
  of the circle is REFUSED, nothing spent ("Не хватает маны: нужно X, есть Y" / "Нет ячейки этого круга").
- Package 54: a spell above the max circle of the class progression and a school ability below its overload
  condition ("удвоенный максимальный круг") WARN, never block.
- Package 52: item requirements (free text + the player's checkbox "Я подхожу под условия" + a named qualification),
  a doll item in another slot, an over-full base or Разгрузка: a yellow mark / a warning line, never a block
  (RULES/gear.md "Containers, requirements").
- Where: RULES/classes.md, RULES/narrative.md, wp/i18n (reason.* / warning.* keys).

## 5. The editor mode
- Free changes (the sheet editor, the class card, Remove of a taken entry, Add for free, catalog editing) are in the
  editor mode only ("Режим редактора", owner package 41 decision 2, RULES/catalog.md "Remove in the editor mode").
- Outside it the player buys with training and plays; every change is still journaled and can be undone.

## 6. Rule sets
- One active rule set: Классик / Годбаунд / Ранниаг (catalog tab "Механики"). A rule set is data: its effects switch
  declared rules (Classic = nothing changed). Switching a chosen one warns (rules_change).
- Where: RULES/modules.md, ARCH/mechanisms.md "Rule sets".

## 7. One code path per action
- A button, a menu entry and a catalog Buy that do the same thing run the SAME command (e.g. the Training tab
  professionalism = Buy of the next professionalism pack, RULES/training.md; Cast and Cantrip = cast_spell).
- A dry run of the same command gives the price / refusal / hover numbers (no second formula in the UI).

## 8. Commands change the character; numbers are computed on read
- The UI never changes the character directly: Session.dispatch -> command -> journal, undo (D5, D25).
- Only base values are stored; every derived number (AC, saves, mana max, pain ...) is computed on read and never
  written back (D6, D18).
- Files of a released version open in every later one: only add; upgrades in one place (D1, ARCH/compat.md).

## 9. Texts in i18n, Russian first
- Code is ASCII only; every text the player sees is a key of wp/i18n/ru.json and en.json (D4, D24). Russian is the
  working language until Phase 3.
- Reasons of refusals are keys too (reason.<id>), never raw English.

## 10. Every function is reachable from the window
- A mechanism that only a test or a Session call can reach is unfinished (package 50 lesson: GAPS_50). Each new
  command gets its button / menu / field, and the walkthrough (Wp_claude/tests/PLAYER_WALKTHROUGH.md) re-runs the
  steps through the window.
- Where: Wp_claude/tests/WALKTHROUGH_51.md, Wp_claude/tests/GAPS_50.md.

## 11. "Не додумывать, спрашивать"
- Owner hard rule (RULES/classes.md, package 49): "Если я сказал, что работает определенным образом, значит
  определенным, и не другим. Не додумывать, спрашивать."
- Where the owner text is silent: no invented formula; the text stays as text with a reminder, and an open question
  quoting the owner line goes to Wp_claude/OPEN_QUESTIONS.md (never asked in the chat).
- RULES/ changes only with the owner's consent; numbers in RULES are tests (CLAUDE.md).
