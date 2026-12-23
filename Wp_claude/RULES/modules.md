# Modules: the rule sets (catalog tab "Механики") [OWNER, package 47, 2026-12-07]
Mechanism: ARCH/mechanisms.md#rule-sets.

## The tab and the choice [OWNER]
- A catalog tab "Механики" (kind mechanics). Entries: Классик, Годбаунд, Ранниаг. Taking one (Add) switches the
  character's rule set. Exactly one is active; Классик is the default for new and old characters.
- Each entry carries a description text.
- The rule sets are DATA (wp/catalog/data/mechanics.json): each entry lists effects that set declared rule switches
  (wp/rules_data/switches.json, target switch:<id>) and other effect targets (base_slots). A new rule set is a new
  entry where the switches allow it.
- Switching later: editor mode only, with the warning "правила изменятся". NOTHING is converted or deleted. Slots and
  mana are stored separately; the rule set only decides what is shown and what pays. Back to Классик: the slots return
  exactly as they were. Current values are not synced; the player fixes them by hand.
- Built reading (Q353): "later" = after a rule set was taken once; the first choice is free (outside the editor
  mode too); taking the active one again is refused (mechanics_active).

## Классик [OWNER]
- "Классик это откат работы программы к заводским (классическим, базовым, стартовым) настройкам согласно правилам" =
  every current rule, unchanged (the entry has no effects).

## Годбаунд [OWNER]
- "дает возможность учить всем классам все заклинания (описание) и запрещает брать слоты в классы".
- Learning any spell is allowed for any class (no class-list limit). Built: switch spell_classes = any; Классик has
  no class-list check either (package 42: the class list of a spell is a label, Q350).
- Slots cannot be taken: the slot purchase set_slots is refused (slots_forbidden); the stored slots are hidden (not
  shown, not paid) and kept (Q349).
- Slot casters use mana and cast by the mage rules (classes_magic.md "Spell cost"): mana cost by the circle table,
  balance = the mana cost, overload X, the mana level limit, the armor mana penalty.
- Example (tests): slot caster, mana 10/10, slots circle 1 2/2, balance 4, circle 1 standard action: Классик -> slot
  1/2, mana 10, balance 4, overload +4; Годбаунд -> mana 9, balance 3, overload +2, slots 2/2 kept and hidden.

## Ранниаг [OWNER]
- Brand: "добавление Бренда в предмет". In Ранниаг a separate EDITABLE line "Бренд" in the item form and view. "В
  случае перехода в другие механики бренд пишется после имени [название бренда]": in other rule sets the item shows as
  "<name> [<brand>]". The brand is kept, never lost. Example: Меч, brand Бренд -> Классик "Меч [Бренд]".
- "Базовая база растет на 3": +3 base points at the start (effect base_slots +3: base 5 -> 8).
- Gear wear [OWNER 2026-12-23]: an "end of mission" action for everything ON the character (worn / held / carried, not
  at the base). A thing with charges or a quantity loses 1 charge / 1 piece INSTEAD of HP; every other thing loses 1 HP
  (min 0; constants mechanics.wear_hp, mechanics.wear_charges). A counter already at 0 stays 0 and the HP stay too.
  «Удалять, когда закончится» works as after «Использовать». One undo brings everything back.
  Example: armor 10 -> 9, a sword 5 HP -> 4 HP, a sword at 0 stays 0, an item at the base unchanged, a wand 5 HP 3
  charges -> 5 HP 2 charges, potions 3 -> 2 (HP unchanged), a wand with 0 charges unchanged; an item without HP is not
  tracked (Q352).
- Exhaustion: the balance max is shown as "энергия". It does NOT regenerate after combat; a short rest gives +1 (not
  above the natural max); 1 BP restores it to max (constants mechanics.energy_short_rest, mechanics.energy_bp_cost).
  Built reading (Q351): the combat hits that lower the balance max (the homerule cap) stay lost after the combat.
  Owner (package 48, Q351): "Длинный полностью регенит все": the long rest restores the energy fully (lost 0).
  Example: max 4 (BP 1 + bonus 3), two hits -> 2 after combat (Классик: 4 again); short rest -> 3; 1 BP -> lost 0,
  max 0 + 0 + 3 = 3 (the spent BP is part of the max, rest.md).
- Not built: the pursuit counter. Narrative only: level-up ritual, loot identification, merchants, clan help.
