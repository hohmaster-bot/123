# Package 47 report - the tower +0 / +4 / +6, the rule sets (catalog tab "Механики"), the owner's character Клементин

Parts P1-P3; one section per part under each fixed heading. Choices not in RULES / the package text are open questions
Q349-Q357.

## Done
- P1 (commit b7fb807): Магическая башня base slots back to +0 / +4 / +6 (owner: "Магическая башня дает 0 / 4 / 6 и
  так далее" = 2 x professionalism from the second): professionalism 1 -> +0, 2 -> +4, 3 -> +6; base 5 -> 5 / 9 / 11.
  RULES/classes.md, decision_log, test_pkg45d / test_pkg46a, breaks p45-vol-tower / p46-tower-number.
- P2 (commits 2b66946 code, 46a80f6 tests, ea6e962 docs): a new catalog kind and tab "Механики" with Классик (default),
  Годбаунд, Ранниаг, each with its description text; the rule sets are DATA (wp/catalog/data/mechanics.json: effects
  that set declared switches in wp/rules_data/switches.json, and base_slots). The character keeps one active rule set
  (Character.mechanics, a snapshot of the entry); the switches are read only from it (wp/model/rule_set.py).
  - Годбаунд: any class learns any spell (switch spell_classes any); slots cannot be taken (set_slots refused:
    slots_forbidden; the stored slots are hidden, not paid and KEPT); slot casters cast on mana by the mage rules
    (mana by the circle table, balance = mana cost, overload, mana level limit, armor penalty).
  - Ранниаг: the item form and the item view get an editable line "Бренд" (Item.brand); in other rule sets the item
    shows as "<name> [<brand>]", the brand is never lost; base +3 (5 -> 8); the combat tab button "Конец миссии"
    (end_mission): every item on the character (worn / held / carried, not at the base, not destroyed) loses 1 HP (min
    0) and 1 charge (usage charges, else consumable quantity); exhaustion: the balance max is shown as "энергия",
    the combat hits that lower it stay lost after the combat (energy_lost), a short rest gives +1, the button
    "восстановить" (restore_energy) spends 1 BP and restores it to max. Numbers in constants.json (mechanics.*).
  - Switching later: editor mode only, the warning "правила изменятся" (a question before the switch in the catalog
    and the result warning rules_change); nothing is converted or deleted; back to Классик the slots return exactly.
  - Not built (owner): the pursuit counter; narrative parts.
  - Docs: RULES/modules.md (new), RULES/index.md, RULES/catalog.md, ARCH/mechanisms.md#rule-sets, view contract,
    TRANSLATION_TODO, review pack. Fixed on the way: a Годбаунд cast wrote the slot pool back and dropped the stored
    circles (bridge._slots_back keeps them).
- P3 (commit 1e27d8d): Клементин.
  - The owner data word for word: Wp_claude/tests/characters/clementine_source.md.
  - Wp_claude/tests/characters/make_clementine.py builds the character ONLY through the commands (rule set Ранниаг,
    stats, Ragmal race pack, languages, Волшебник level pack, Трансмутация, Фамильяр, Книга заклинаний, the purchases
    in the owner's order, 21 spells, unarmed combat, ranks, items) and saves clementine.json (both force-added: the
    folder name "characters/" is in .gitignore for the user's own saves).
  - Tests model/test_pkg47b.py (12 cases): training 1000 spent / 0 left with every row's price equal to the owner's
    table; spells 7 (circle 0) + 13 (circle 1) + 1 (professionalism); every number on the sheet; save / load equal;
    Ранниаг -> Классик -> Ранниаг keeps everything (only the journal differs); the file opens in the app.
  - Differences: one (Кулинария +9 sheet / +6 app, Q354). Left out (not in the data): drives, courts, quirks.

## Tests and breaks
- `python Wp_claude/tests/run_all.py`: suites 160, passed 160, failed 0.
- `python Wp_claude/tests/break_check.py`: entries 821, caught 821, missed 0 (Final: the full run at the end of the package; before it 4 entries were retargeted / refixed after an earlier full run: p34-editor-gate, p40-remove-editor, p38-reroll-store, p45-fuzz-abilities -> new case fz-abilities).
- New suites: model/test_pkg47a.py (13 cases: the data, the switches, Классик unchanged, Годбаунд slots / spells /
  mana cast, Ранниаг brand / base / mission / energy, switching, editor gate, save / load; the owner lines quoted in
  the cases), ui/test_p47.py (2: the tab, the brand line / End of mission / energy in the window; screenshot
  ui_shots/catalog_mechanics_dark.png), model/test_pkg47b.py (12, Клементин).
- New breaks: pkg47.py, 26 entries (p47-* for every P2 rule, p47-cl-balance / p47-cl-regen / p47-cl-familiar).
- Updated: test_pkg39b / ui/test_p39b (461 / 462 entries with the 3 rule sets), storage/test_catalogs (the new kind),
  app/test_topics (set_slots refreshes the spells panel), ui/test_p35a (lists only the shown combat buttons: "Конец
  миссии" is shown only in Ранниаг), pkg39 p39-ui-take retargeted (the catalog now asks the command by kind); app/test_fuzz new case fz-abilities (the
  package 45 fuzz find as a fixed check: the random sequence changed with the new commands); pkg34 / pkg38 / pkg40
  break lines retargeted to the changed code lines (commit 743dc47).

## Changes to old rules
- RULES/classes.md: Магическая башня +0 / +2 / +4 (package 46, Q339) -> +0 / +4 / +6 (owner, package 47).
- RULES/modules.md new; RULES/catalog.md: the kind mechanics; RULES/index.md: the row.
- No other rule changed: Классик has no effects, every current number stays.

## Assumptions
- Q349: the hidden Годбаунд slots are kept and shown again in Классик; nothing paid while hidden.
- Q350: "any class learns any spell": the app never had a class-list check (package 42 label), so Годбаунд changes
  only the switch, not a behavior.
- Q351: the exhaustion "lost" part = the combat hits on the balance max (the homerule cap) that would come back after
  combat in Классик.
- Q352: an item without HP is not tracked by the wear (only its charges).
- Q353: the first rule set choice is free (outside the editor mode); later switches need the editor mode.
- Q355-Q357: Клементин readings (hand-typed class numbers, Грамотность as a catalog training, the purchase order, the
  rule set Ранниаг because Ragmal is a Ranniag race pack).

## Open questions (ids)
- Q349, Q350, Q351, Q352, Q353 (rule sets), Q354 (Кулинария difference), Q355, Q356, Q357 (Клементин readings).

## Клементин: the numbers table (sheet vs app)
Rule set: Ранниаг (ASSUMPTION confirmed by the data: the Ragmal race pack is in packs/ranniag.json).

| Number | Sheet | App | Same |
|---|---|---|---|
| HP | 4/4 | 4/4 | yes |
| Spirit | 5/5 | 5/5 | yes |
| Mana | 8/8 | 8/8 | yes |
| BP | 1/1 | 1/1 | yes |
| Balance (энергия) | 4/4, restore +1 | 4/4, restore +1 | yes |
| HP per 1 BP | +6 | +6 | yes |
| Fort / Ref / Will | +2 / 0 / +2 | +2 / 0 / +2 | yes |
| BAB / CMB / CMD | 0 / 0 / 10 | 0 / 0 / 10 | yes |
| AC / touch / flat-footed | 10 / 10 / 10 | 10 / 10 / 10 | yes |
| Speed | 20 | 20 | yes |
| Initiative | 0 | 0 | yes |
| Languages | Мордон (native), Лютц | Мордон (native), Лютц | yes |
| Кулинария (III) | +9 | +6 | NO (Q354: the familiar +3) |
| Обработка дерева (III) | +6 | +6 | yes |
| Концентрация | +3 | +3 | yes |
| Магия (Spellcraft) | +6 | +6 | yes |
| Искусство магии (Arcana) | +6 | +6 | yes |
| Weapons | stick, fists | Палка (item), unarmed combat | yes |
| Other | mage's book, components | Книга мага, Магические компоненты | yes |

| Training row | Owner | App |
|---|---|---|
| Особое: Грамотность | 100 | 100 |
| Класс: Профессионализм 1 | 300 | 300 |
| Спец: Кулинария | 0 | 0 |
| Прод: Обработка дерева / Концентрация / Магия / Искусство магии | 40 / 60 / 80 / 100 | 40 / 60 / 80 / 100 |
| Магия: Круг 0 x7 / Круг 1 x13 | 56 / 169 | 56 / 169 |
| Оружие: Владение руками | 50 | 50 |
| Навыки: Ранги I x3 | 45 | 45 |
| Total / left | 1000 / 0 | 1000 / 0 |

Left out (not in the package data, not invented): drives, courts, quirks from the sheet.
