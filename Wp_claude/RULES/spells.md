# Spell record [OWNER]
A spell is: name + damage (if any) + range or AoE (if any) + optional effect (bonuses/penalties) + link to the spell + description.
- The effect is quick to reach from the spell and from the buffs list (see buffs.md "is buff").
- Damage depends on level, types, areas, range [editor BETA].
- Cost: mana/slot/overload rules in classes_magic.md.
- Stance (combat.md): a feat with a checkbox "is stance". Feats can already give permanent bonuses and penalties through the universal
  bonus/penalty block, so a stance may e.g. disable the Dex bonus to AC. Only a checkbox, no special fields.
  [package 12] Built as combat.md "Stances" (is_stance + active_stance). "Disable a bonus" (Dex to AC, dodge) is a block
  effect since package 13 (buffs.md "Block effects", e.g. block_bonus dodge on ac).

## Metamagic [OWNER, package 10, docs only; not built]
- Metamagic "+1 circle" raises the spell cost by 2 mana (circle table 0, 1, 3, 5, 7, 9, 11, 13, 15, 17 for circles 0-9).
- A cantrip (cost 0) with +1 circle costs 2, so it is available from level 2 (the per-spell limit = level of mana,
  classes_magic.md "Mana level").
- Slot casters use a slot of the needed circle; the same per-spell limit applies.
- [OWNER, Q62 accepted] Each further +1 circle adds another +2 mana.

## Spell list [OWNER, package 53]
- The Spells tab is the list: filters circle, school, name, "known / all" (known = the character's spells; all = the
  spell catalog). Hover = the spell card (description, casting time, range, target / area, duration, save, SR,
  components, school), the LIVE cost for this character, the upgrades taken, the source (book / catalog entry).
- "Произнести" on the row spends what the cast rules say (classes_magic.md "Spell cost"; the armor rule: classes.md
  Q381 / Q383). Not enough mana / no slot: a Russian warning, never a block; the mana goes to 0, no slot is spent;
  the cost of the missing part: Q392.
- "Изменить": the spell form (name, circle, school, description, range, duration, save, components, own mana cost:
  empty = the circle table); saved with the character; the editor mode: the full form.
- "Усиления": the spell mastery upgrade (progression.md "Spell mastery": 25 * (1 + circle^2), 3 slots) with the price
  and the slots before buying; the taken upgrades on the row. A metamagic upgrade does not change the cast cost: Q391.
- Spell prices (training.md): 20 + 10 x circle^2, book / teacher half, then the spell price discount [OWNER, Q377
  closed as built]. Catalog Buy pays it; Add (free) only in the editor mode.
- The classic spell catalog: Pathfinder 1e OGL data (wp/catalog/data/spells/SOURCE.md), module "classic", English
  texts; circle = sorcerer / wizard level, else the lowest class level (Q390).
