# Spell record [OWNER]
A spell is: name + damage (if any) + range or AoE (if any) + optional effect (bonuses/penalties) + link to the spell + description.
- The effect is quick to reach from the spell and from the buffs list (see buffs.md "is buff").
- Damage depends on level, types, areas, range [editor BETA].
- Cost: mana/slot/overload rules in classes_magic.md.
- Stance (combat.md): a feat with a checkbox "is stance". Feats can already give permanent bonuses and penalties through the universal
  bonus/penalty block, so a stance may e.g. disable the Dex bonus to AC. Only a checkbox, no special fields.
  [package 12] Built as combat.md "Stances" (is_stance + active_stance). "Disable a bonus" (Dex to AC, dodge) is a block
  effect since package 13 (buffs.md "Block effects", e.g. block_bonus dodge on ac).

## Metamagic [OWNER, package 10; built in package 54]
- Metamagic "+1 circle" raises the spell cost by 2 mana (circle table 0, 1, 3, 5, 7, 9, 11, 13, 15, 17 for circles 0-9).
- A cantrip (cost 0) with +1 circle costs 2, so it is available from level 2 (the per-spell limit = level of mana,
  classes_magic.md "Mana level").
- Slot casters use a slot of the needed circle; the same per-spell limit applies.
- [OWNER, Q62 accepted] Each further +1 circle adds another +2 mana.
- [OWNER, package 54, decision 3] "Разделяем источники. Есть заклинания, которые знает персонаж. Они могут быть с
  улучшениями (например, +3 к концентрации или метамагия). Это значит, что заклинание не меняет стоимость в мане, но
  при этом может иметь особые эффекты. Черта позволяет усиливать заклинания. Если открываешь список заклинаний,
  которые знаешь, можешь выбрать «Произнести» или «Метамагия» (две кнопки вплотную к названию заклинания).
  Произнести = как обычно. Метамагия покажет доступные метамагии, и если навести мышкой - считает изменения (тултип:
  есть такая-то метамагия и даёт то-то). Если нет метамагии (черт), этой кнопки даже не будет."
  - Learned upgrades (spell mastery, progression.md, incl. a learned metamagic) are part of the spell: NO mana change
    (Q391 closed); their effects are shown on the row and the hover.
  - Metamagic FEATS: a feat may carry a metamagic (name, circle increase, an optional "up to" increase, effect text,
    damage percent, damage at the maximum). Catalog (module "classic", PF1e circle increases): Усилить заклинание
    (Empower +2, damage x1.5), Максимизировать заклинание (Maximize +3, damage at the maximum), Продлить заклинание
    (Extend +1), Ускоренное заклинание (Quicken +4), Безмолвное заклинание (Silent +1), Неподвижное заклинание
    (Still +1), Увеличить дальность заклинания (Enlarge +1), Расширить заклинание (Widen +3), Повысить круг заклинания
    (Heighten: +1 up to circle 9, the player picks). The player's own ability may be metamagic (the own-ability form:
    +circles, effect, damage %).
  - The known spell row: "Произнести" and "Метамагия" next to the name; "Метамагия" only with a metamagic feat; its
    menu lists the metamagics (every rise of a Heighten-like feat up to circle 9); the hover computes the cast with it
    (new circle, mana = the spell cost + 2 x rise, balance, overload, the effect, the changed damage); choosing one
    casts it (cast_spell metamagic=<feat>): the same rules as a cast (not enough mana = refused; the mana level
    limit; a slot caster spends a slot of the raised circle; a cantrip raised is a circle 1+ spell). "Изменить" and
    "Усиления" are the bottom buttons of the selected row.
  - Example (tested): Sleep (circle 1, 1 mana) with Empower at level 5: circle 3, mana 5, balance 5, overload 2.

## Spell list [OWNER, package 53]
- The Spells tab is the list: filters circle, school, name, "known / all" (known = the character's spells; all = the
  spell catalog). Hover = the spell card (description, casting time, range, target / area, duration, save, SR,
  components, school), the LIVE cost for this character, the upgrades taken, the source (book / catalog entry).
- "Произнести" on the row spends what the cast rules say (classes_magic.md "Spell cost"; the armor rule: classes.md
  Q381 / Q383). [OWNER, package 54, decision 2; the package 53 warning reverted, Q392 closed] "Если маны не хватает,
  каст невозможно использовать. Должно писать «не хватает маны»." Not enough mana: refused, nothing spent, "Не
  хватает маны: нужно X, есть Y"; a slot caster without a slot: refused, "Нет ячейки этого круга".
- "Изменить": the spell form (name, circle, school, description, range, duration, save, components, own mana cost:
  empty = the circle table); saved with the character; the editor mode: the full form.
- "Усиления": the spell mastery upgrade (progression.md "Spell mastery": 25 * (1 + circle^2), 3 slots) with the price
  and the slots before buying; the taken upgrades on the row. A metamagic upgrade does not change the cast cost: Q391.
- Spell prices (training.md): 20 + 10 x circle^2, book / teacher half, then the spell price discount [OWNER, Q377
  closed as built]. Catalog Buy pays it; Add (free) only in the editor mode.
- The classic spell catalog: Pathfinder 1e OGL data (wp/catalog/data/spells/SOURCE.md), module "classic", English
  texts; the catalog circle = sorcerer / wizard level, else the lowest class level.
- [OWNER, package 54, decision 5; Q390 closed] "В закле укажи в описании, какие классы на каком круге могут брать, и
  всё. Не запрещай брать, но не удаляй описание. Если добавляешь себе спелл, просто выбирай, каким кругом его
  занести." The class levels are kept (card "Круги по классам"); Buy / Add asks the circle (default = the catalog
  circle); the price (training.md) and the cast cost follow the chosen circle, stored on the character's spell; never
  refused by class. Tested: Fireball as circle 3 = price 110, cast 5 mana; as circle 4 = 180, 7 mana.

## Another cost [OWNER, package 80, Q527]
A spell costs mana unless it says otherwise: its own charges, or a resource (one of the sheet or one it brings). The
cast then spends that instead of mana: no mana, no armor surcharge, no slot; balance and concentration as usual; a
metamagic surcharge stays in mana (assumption, open question). Not enough = refused, nothing spent.

## Spell damage [OWNER, package 54, decision 6]
- "Урон у заклинаний как правило несколько кубов на уровень или +куб каждые 2 уровня. Надо просто иметь возможность
  добавить это в уроне."
- A damage part (form "Изменить" table "Урон", the catalog card field damage): dice count (a formula, may use level),
  die, "+ кубов" for every "уровней" caster levels, the cap of dice (0 = none), the flat part (a formula), the damage
  type, the save. Caster level = the character level (Q170); [OWNER 2026-12-10, package 61] pain does NOT lower
  the caster level: the pain penalty applies to rolls only (checked: no code lowers it; tested). Shown COMPUTED in the row and the hover ("5d6 огонь"),
  no rolls; Empower shows "x150%", Maximize "максимум N".
- Examples: Fireball 1d6 per level, max 10d6 (level 5 = 5d6, level 12 = 10d6); "+1d6 каждые 2 уровня" = 1 die per 2
  levels; Magic Missile "1d4+1 за ракету, +1 ракета за 2 уровня после 1-го, макс 5" fits the formulas: dice and flat
  min(1 + (level - 1) / 2, 5) (level 9 = 5d4+5).
- [OWNER 2026-12-25 20:18, package 91] "If there is no button of the damage, it should be added." Every shipped spell and
  power whose text names dice has them as data (655 entries) or a written reason why not (240: a duration, a number of
  targets, a check, an example, a weapon ...). The numbers come only from the description. Three more fields of a part:
  what it is (damage, healing, temporary HP, nonlethal damage, bleeding, damage of a characteristic, negative levels ...),
  the case (the living, the undead, every round, after a successful save ...; "with the one before" = one throw with the
  part above it), how many throws one cast makes (rays: each has its own roll to hit and its own tick).
- The throws of a spell: the parts of one thing for one case are one throw. The first throw is the ordinary one: its button
  "Damage 5d6" / "Healing 1d8+5" stands in the row of the list, the others under "v" beside it. The wheel: up to three parts
  behind the sector. The small menu of a quick cell: all of them. After the cast it is "the last spell" (its button, the
  other cases, the ticks of the rays) when the throw follows the cast itself; "every round" and the like are thrown by
  their own button and do not push out the last attack. A throw never costs mana or actions.
- Pain and morale act only on a damage roll (damage, nonlethal damage), not on healing or the rest. [ARCHITECT, Q629]
- "1d6 per two levels" at level 1 is 0 dice, as the text says. [Q630] A power counts the dice of its base price; what more
  points give stays in the text.

## The statuses of the spells [OWNER 2026-12-28, queue task 40]
- Every spell of circles 0-3 whose text gives numbers starts its status by the cast (339 spells from the audit tables; what stays
  only words: `spells/left_out.tsv` in the archive `ergo/data/prepared.zip`: enchanting a chosen weapon, a choice at the cast, DR that is used up). Of the
  circles above: Enlarge / Reduce Person Mass, Animal Growth, Righteous Might, Legendary Proportions, Frightful Aspect.
- Bless: morale +1 to hit and to saves against fear. Aid: the same + temporary HP 1d8 + caster level (at most +10). They do not add up,
  nor with the morale scale (one kind, morale). Divine Favor: luck, +1 to hit and weapon damage for each 3 caster levels (+1
  to +3), 10 rounds.
- `level` in the effects and the rounds of a spell status = the level of the CASTER (a Ranger: his level - 3), put in at the cast.
- What a status counts since it began (blows, attempts) is the formula word `events`: it starts with 0 (Blood Armor +0, then +1 ...
  +5); `stacks` starts with 1 (how many times it hangs). The number is set in the card of the status.
- Resist Energy (Communal too) asks which energy at the cast and starts that ONE: 10, from caster level 7: 20, from 11: 30.
  Closed without an answer = nothing is cast and nothing is paid. Field of the row: `pick`.
- Tests: model/test_p96r_spells, ui/test_p96r_cast.
