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

## Организации (бренды), только Ранниаг [OWNER 2026-12-23, package 84 A]
- An organisation: name, link to its shop, text, a base bonus (effects and text), lines ("condition as text" with
  effects and / or text, optionally one trigger or one button, optionally a chance for the end of a mission), a stamp
  (5 forms, 9 colours). The catalog ships five (wp/catalog/data/organizations.json); the player makes his own under
  «Создать...» -> «другое». On the character: a copy with the ticks of its lines. Taking costs nothing.
- A thing has its organisation beside the old text «Бренд» (a plain word of the player, no organisation: gives and
  disturbs nothing).
- COUNT [OWNER 2026-12-24, replaces «the bag and plain things at the base do not count»]: EVERY thing the character owns,
  wherever it lies: the doll, the hands, «Разгрузка», the BAG, the BASE, base buffs («Нематериальный»). NOT counted:
  destroyed things, a quantity of 0, a used up thing with 0 charges. A thing at 0 HP counts. One thing of X anywhere is
  enough to make X active; one thing of another organisation anywhere = no bonus of any. The strip of stamps names every
  counted thing with its place. The end of the mission is not changed: wear touches only what is ON the character.
- Exactly one organisation among the counted things (one thing is enough) -> it is ACTIVE: its base effects and the
  ticked lines are effects of an ordinary source («Источники»: «Организация: ...»); no base slots, not a status. Two or
  more: no bonus of any. The first bonus always works, the others the player ticks himself. No message when it comes or
  goes: only the strip of stamps (one colour = works; all grey = two brands). Other rule sets: nothing shown or counted,
  the data stay.
- The five: Корпус Гача (Выживание +2, Знание (природа) +2; «Монстры 1+» БП +1); Железный Кулак (every thing
  hardness +1; «Материализм 3+» chance 70 %); Архивариусы Мордо (Знание (история) +2, (религия) +2; «Хранитель клятв
  1+» after a fight a button: +2 HP, or 1 BP when HP are full); Лавка Николы (Дипломатия +4, Харизма +1; buttons
  «+1 мана», «+50 опыта»); Врачебный дом Кашит (ХП +4). The words of every line: the catalog file.
- Tests: boots and cloak of Гача worn, a ring without brand: active, Выживание +2; tick «Монстры 1+»: БП max +1; a
  potion of Кашит in «Разгрузка»: off; to the bag: still off; used up: on. A ring of X worn + a foreign thing in the bag
  or at the base: off; the foreign thing sold or destroyed: on; only one thing of X, in the bag: on; every step undone.

## Конец миссии: шанс не терять ХП [OWNER 2026-12-23, package 84 B]
- A ticked line of the ACTIVE organisation, or an effect of an item / status «Шанс не терять ХП в конце миссии, %».
  Several sources: the LARGEST chance, never added. The program rolls d100 for EACH thing that would lose HP: a result
  at most the chance = loses none. Things that lose charges / quantity instead: no roll. The brand is looked at BEFORE
  the wear. (The second exception of "the program does not roll"; the first: status damage by rounds.)
- After the wear one window (it can be copied), the same in the journal with the rolls: the brand's bonus worked, lost no
  HP, lost 1 HP (left of most), lost 1 charge (left), broken or used up (only what came to 0 by this wear; «сломан» at
  half HP is not listed). A thing with «Удалять, когда закончится» is named before it goes. One undo brings all back.
- Test: chance 70, rolls 43, 88, 70, 71 for four things of 2 HP -> 2, 1, 2, 1.

## Товары лавок и «Малефикус» [OWNER 2026-12-24, package 85]
- Шестой отдел: «Малефикус» (`maleficus`): сопротивление заклинаниям 8 (не складывается, действует большее: эффект с
  пометкой replace, Q571); строки «Общество 3+» (Стойкость +2), «Мрачный Путь 1+» (квирки дешевле на 1 духа, текст),
  «Вигна Иллюмина 1+» (сопротивление огню 3), «Стальной Змей 1+» (+2 к атакам своих существ, текст).
- Всё, что ложится на лист, из шести лавок: отдельная карточка на лавку, файлы `catalog/data/*__ranniag.json`.
  НЕ взяты «Информация», «Торговые товары», «Покупают», услуги, «Посещение мессы», «любое оружие +25 %».
- Поле записи каталога `organisation` (id организации): бренд приходит вместе с вещью. Куплена или добавлена —
  персонаж без этой организации получает её (без галочек), одна отмена. В других правилах остаётся только слово
  «Бренд». В каталоге печать рядом с названием и фильтр «Бренд».
- Цена — числом в МЗ («Купить» берёт деньги, при нехватке предупреждает). «N сл. Базы», «N б.» — места базы; вес
  «L» = 1 л, «N» = N*10 л. «Редкость» — строка в тексте, ИЛВЛ 0. Требования — в `requirements`, не блокируют.
- Обычные группы оружия — позже [OWNER 2026-12-24]: луки получают Semper Elīgit, палочка и инструменты Nīnia Agit,
  арбалет и кинжалы — «Базовое/простое»; что просит лавка, сказано в тексте.
- Расходники: «при использовании» (хиты броском, ОТ, мана, БП, комфорт), статусы «на час / сутки / цикл» снимаются
  руками, заряды; действие на другого — текст.

## Names and lists of a rule set [OWNER 2026-12-24, package 86]
- A rule set may name things its own way (Ranniag: the balance is "energy", money is MZ): the words stand in
  wp/i18n/names.json and the field "names" of the rule set; a text marks the place {~balance.gen}.
- A list (catalog, chooser) starts with the things of the present rule set and the common ones; the others by the
  filter "Game module" ("Classic" counts as common, Q576).

## What the catalog shows, and switching [OWNER 2026-12-24 / 25, package 87C C]
- A rule set says for a kind of the catalog what stands there by itself: the common things and its own (the default) or only its
  own (`mechanics.json`, `seen`). Годбаунд: armor and shields only its own. The filter shows the rest («Ещё N в других модулях»).
- `instead_of`: an entry of a module stands in the place of a common one; where the module is seen, the common one is not.
- A technique or a level line of a common group may carry the mark of a module: it is offered only under that rule set.
- Switching converts and deletes nothing: there and back = the same character. What a style of another rule set brings sleeps
  (not seen, not counted, not offered) and wakes with its counters, stars, order and uses; only an active stance goes off.
- A counter with a number for the start of a combat («Ритм», «Искра») goes back to its start at the END of a combat and is grey
  outside of one. Tests: model/test_p87c_rules.
