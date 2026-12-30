# Weapon proficiency (mastery) [OWNER, pasted text]

## Levels 0-12
0 none, 1 Novice, 2 Apprentice, 3 Amateur, 4 Skilled, 5-7 Specialist I-III, 8-11 Expert I-IV, 12 Master.
Level is per weapon "target" (see scale). Weapon stores required level (qualification level) and difficulty.
- Not qualified (level < required): -4 to hit, no free attacks. There is nothing in between [OWNER, package 78]: «Если Вы не
  квалифицированы на оружии, то Вы получаете -4 к попаданию и не можете делать им свободные атаки. А, других видов штрафа за
  невладение нет. Либо владеешь либо нет.» (The gap of armor / shield proficiency, training.md, is another rule.)
- Qualified: may use maneuvers of the weapon group; some weapons unlock extra bonuses at higher levels.

## Difficulty and scale
- Difficulty (learning complexity): set by GM, stored on the weapon group. Usually = weapon generation: 1 medieval, 2 first-gen firearms, etc.
  Some weapons have raised difficulty. App only records it.
- Scale: 1 = one named weapon (my sword Nirgod); 2 = a variety (long swords); 3 = a country/school group ("Fatom heavy blades").
  Hierarchy: group (3) contains variety (2) contains named weapon (1).

## Cost of +1 grade
cost = (30 + 5*X) * difficulty * scale
- X = number of weapon groups already developed to Expert (8) or higher, excluding the group being raised.
  [OWNER] Any node of any scale counts (child or not). Test: three experts (8, 9, 10): each expert X = 2, any other weapon X = 3.
- Cost grows only through OTHER groups at expert+.
- Examples: X=0, difficulty 1, scale 2 -> 60. X=2, difficulty 2, scale 3 -> (30+10)*2*3 = 240.

## Combat basics (one-time per weapon branch)
- Cost 50 / 100 / 150 for scale 1 / 2 / 3 [OWNER confirmed]. One-time raise by (5 - difficulty) grades
  (difficulty 1 -> +4) for the named weapon / variety / group.
- Does NOT stack with itself [OWNER confirmed]: effective basics bonus of a weapon = max over all its ancestors, never a sum.
  Example: grandpa's sword (scale 1, 50) + long swords (scale 2, 100) + heavy blades (scale 3, 150) -> grandpa's sword level stays 4, not 12.
  Taking the +4 on another ancestor never makes it 8.
- Data need: each weapon stores its parents (variety and group); one variety can sit in several groups
  (e.g. long swords in "Eastern fighting style", scale 3).
## Bonuses by tier (player picks)
Specialist I/II/III (levels 5,6,7): one pick each, 3 picks total. Need 3 specialist picks before expert picks start.
- Parry +1; weapon durability +30%; proficiency bonus to attacks +1; crit range +1; ranged range +10 ft; balance regen +1/turn.
Expert I-IV (levels 8-11): one pick each, from expert or specialist lists.
- Weapon HP +1; durability +70% (stacks with specialist); damage +3; ignore first vulnerability in a fight; ignore 20% cover;
  lucky attack +1; first ranged attack each round can be parried.
Master (12): one pick from master, expert or specialist lists.
[package 15] Picks without a numeric effect are STORED ONLY (no mechanics): reroll one d20, one attack per turn
without the [attack] tag, once per combat restore all balance as a free action, ignore the first vulnerability,
ignore 20% cover, the first ranged attack can be parried. Combat basics are bought with buy_combat_basics.
- Reroll one d20 with this weapon; one attack per turn without [attack] tag; once per fight free action: restore all balance.
Repeat limits: a specialist bonus may be picked again (2nd time) from expert level; 3rd time at master.
An expert bonus may be picked a 2nd time at master.
Tests: after 3 specialist picks all different, expert picks open; at level 9, picking "crit range +1" a 2nd time is allowed; 3rd is not until 12.

## Weapon groups and attack records [OWNER]
- A weapon group is a list of weapons sharing bonuses created by mastery (e.g. "Basic/simple": dagger, club, staff,
  light crossbow, bolts). A weapon may be in any number of groups.
- Attack, damage, parry and other bonuses come from ONE chosen group only; bonuses of two groups at once are not
  possible. Bonuses of parent (higher) groups are NOT added. (Grade levels and combat basics still follow D16.)
- Group "Contact" (level 0) is in every new character and in the catalog. "Unarmed combat" is an ordinary WEAPON
  (catalog entry) in group Contact, with its own mastery node of scale 1 (or 2) [OWNER]. Unarmed combat needs no
  weapon in the hands. Its passive bonuses (parry, balance regen) work always, even when armed; its attack and damage
  bonuses work only on the unarmed attack [OWNER, Q18].
- Group "Basic/simple" is special: no qualification, no maneuvers or special abilities, it cannot be trained; attacks
  with these weapons take no -4 qualification penalty.
- A weapon without any group is such a simple weapon (package 80): saved without a group, it gets Basic/simple.
- Weapon card fields (owner's table): name, price (a plain number, package 70), damage small and medium (dice), crit (range and multiplier),
  range, weight (stored in balks, «б»), type (P/S/B), qualification (e.g. "Skilled", "Specialist 2"), finesse, hands (1H/2H),
  hardness (HD), item HP, list of groups. A value "Vary." is allowed: the field stays empty and is marked variable.
  Ammunition (bolts) are separate items with a piece counter.
- Catalog rows (owner's table, more later):
  Contact: Unarmed combat (1d2/1d3, crit 20, B, Skilled, finesse, 1H, no HD/HP); Stiletto (5 sp, 1d3/1d4, x3, weight L,
  P, Skilled, finesse, 1H, HD 10, HP 1); Spiked gauntlets (5 sp, 1d3/1d4, x2, weight L, P, Skilled, finesse, 1H);
  Improvised weapon (damage, weight, type, hands variable, x2, Skilled); Hidden thief weapons (all variable,
  Specialist 2, finesse, 1H).
  Basic/simple: Dagger (1 gp, 1d3/1d4, 19+, 10 ft, weight L, P/S, finesse, 1H, HD 10, HP 1); Club (-, 1d4/1d6, 20+,
  weight 1, B, 1H, HD 5, HP 2); Quarterstaff (2 sp, 1d4/1d4 and 1d6/1d6, 20+, weight 1, B, 2H, HD 5, HP 2);
  Light crossbow (1 gp, 1d6/1d8, 19-20, 80 ft, weight 1, P, 2H, HD 3, HP 2); Bolts x10 (1 sp, weight L, HD 0, HP 1, ammo).

## A group and what follows it [OWNER 2026-12-24, package 84]
Changing a group never makes the player set attacks up again or take a weapon off and on: groups, techniques, stances,
resources, doll, attacks and wheels follow. A record whose group is not among the thing's groups counts as the automatic
way (nothing in the file is lost). A group changed in the catalog reaches the character through ONE place; a character
that was closed is refreshed on opening from the player's OWN catalog (one journal line). A technique removed from the
group goes without an error and comes back when it is back; a changed name is seen everywhere.

## A weapon with its own name continues its style [OWNER 2026-12-24, package 85]
Owner words: a personal weapon is of the same style or its direct continuation, and gets all its bonuses.
- The parents of a named node are ALWAYS the groups the thing has now (computed on read, Character.weapon_catalog); the
  stored ones count only when the thing is gone.
- The group it continues: the field of the thing «Продолжает» ("" = automatic: a style before a plain group, then the
  highest level). Shown in the item form beside «Использовать как», for a weapon trained by name with two or more groups.
- Its level = the larger of its own and the level of the continued group. Training prices are counted as before.
- Picks: slot by slot, its own first; an empty slot takes the pick of the continued group. Never both in one slot; a
  taken pick that breaks the rules of repeating is left out (mastery.picks_of, the one place). The sheet says «от стиля X».
- The continued level opens nothing of ANOTHER group of the thing (techniques count the named weapon's own level there).
  Automatic way: at an equal level the weapon by its name wins over the group it continues.
- Tests: style 6 with picks in 5 and 6, knife by name 0 -> level 6 and both picks; knife 7 with its own pick in 5 -> own
  in 5, the style's in 6, 7 free; the style written later; the style taken off; two groups; a status «×3» of the style
  goes down by an ordinary attack. A character without a named weapon: nothing changes.

## A style has its own list of weapons [OWNER 2026-12-24, package 87B]
Owner words: "the dagger is the same for everybody; when you put it on you choose with which style you use it, one or the
other. There is no sense in separate items for a style".
- The style (field `arms` of the group: kind of weapon + the level it needs HERE) names its weapons; a thing fits its own
  groups and every style of the sheet whose list names its kind, whoever sold it (mastery.groups / needed, the one place).
- The needed level belongs to the pair style + weapon: the plain dagger needs nothing in the basic group and 3 (Любитель)
  in Me liquescit. Without a line in the list: the level of the thing. Below it -4. Nothing changed in the numbers:
  dagger, knuckles, wand, long bow 3; instruments, composite and siege bow 4; liquid flame, CQB 6.
- Which one is used: the choice of the player («Продолжает» = the same field), else the best one without the -4.
- Two or more TRAINED fitting groups and nothing chosen: the question «Каким стилем?» when the thing is taken in the hand;
  the right button on the attack changes it at once, free, one undo. The basic group is not trained: no question.
- The row and the hover say why the -4 stands: the needed level, his level, the price of the next one.
- An entry with `replaced_by` is offered nowhere; who has it keeps the name and the price, it is of the kind of the other.
- Tests: test_p87b_styles.py.

## Weapon card details [OWNER]
- Shield as a weapon [OWNER, package 5]: a shield can be used as a weapon, improvised (group "Contact") or as a
  separate weapon with its own rules (then the card lists its groups). A shield in a hand has BOTH its shield bonus to
  AC and an attack record; its hands are counted once. By default the shield's attack record is in group "Contact"
  (improvised). Test: shield + sword in hands, the shield has an attack record, AC with the shield stays, 2 hands used.
- Double weapon (quarterstaff): the card has two damage rows, one per end. A normal attack uses the TOP row.
  A double weapon counts as fit for two-weapon fighting; its other end counts as a light weapon.
  Quarterstaff "1d4/1d4 and 1d6/1d6" = small 1d4 on both ends, medium 1d6 on both ends.
- Light and finesse are ONE flag (column "F." of the table). An unarmed strike is always light.
- Spiked gauntlets: you cannot parry with them; it is the same as parrying with an empty hand.
- Unarmed combat has no privileges [OWNER, Q20]: its qualification is Skilled (4); until it is trained to level 4
  the unarmed attack takes the -4 "not qualified" penalty.

## Damage parts [OWNER, package 73]
Owner words: "если мой меч наносит д6 физ и д6 огонь то нужно иметь возможность это записать. Просто что бы видно было."
- The card of a weapon may have more damage parts: how many dice, the die, a number, the type. The count and the number may be
  formulas of the level, like the damage of a spell. They belong to this weapon and are shown while it works.
- Any other source (an enchantment = the "activated" tab, a status, an ability, a ring ...) adds a part by an effect «Ещё урон:
  <type>» with the value 1d6, 1d6+2 or 2. It stands at every attack; an effect of a weapon or bound to a weapon: only there.
- The attack shows the whole line: «1d6+3 рубящее + 1d6 огонь»; the hover names the source of every part. The type of the first
  part comes from the card (P / S / B = колющее / рубящее / дробящее).
- Shown only: nothing is rolled, added to the damage number or applied by itself.

## Training any group [OWNER, package 78]
- Any character trains any weapon group, also a non-standard one of his own catalog. The shipped base groups stay as
  they are. Buying a grade or combat basics of a group that is not on the sheet puts it there at level 0 in the same
  command (its parent groups come too, at level 0); prices and refusals: "Cost of +1 grade", "Combat basics".
- The catalog «Группы оружия»: «Добавить» puts the group on the sheet at level 0 (free: level 0 gives nothing), in
  play too. Basic/simple cannot be added.
- The sheet editor (editor mode) sets the bought grades and the basics of a group for free and takes a group off.
- The named weapon (scale 1): every weapon item with groups may be trained. Node "named:<item>": scale 1, parents = the
  groups of the item, difficulty = the lowest difficulty of its groups, title = the name of the item (after the item is
  gone: the stored title; the node stays, it was paid with training). Made by the first purchase.
  Test: basics of the sword 50, of its variety 100, of its group 150 -> the named sword stays at level 4, not 12.

## Ways of use [OWNER, package 78]
Owner words: a saw-sword is an axe and a sword; we know both, so there are maneuvers of both groups; the player chooses
how he uses it by editing the item («Не думаю что нужна стрелка. Ведь можно просто отредактировать предмет»).
- The ways of a weapon = its groups + its named weapon when that is on the sheet.
- The item field «Использовать как»: Автоматически / a group / «Именное: <name>», shown for a weapon with two or more
  ways. Kept in the attack record of the item. No arrow or combination on the attack row, no question on equip.
- Automatic = the way with the highest level, a tie = the first one (assumption of the architect).
- Bonuses come from the chosen way only; every group of the weapon keeps opening its maneuvers.

## A weapon is learned inside one group [OWNER 30 Dec 2026, package 102]
Owner words (05:08, 05:11): «Кулаки есть в стиле Mē liquescit. Значит я могу выучить ТЕ кулаки, драться ими по правилам стиля и не уметь по
оружейной группе "Контактное". Так и посохом: был бы он в стиле, я учился бы драться в стиле, а не по оружейной группе».
This is newer than "parents = the groups of the item" above (package 78) for everything bought from now on.
- Three things can be learned, each inside ONE group or style, its only parent: my weapon by its name (scale 1: a grade 30, the basics 50), the bare
  hand (scale 1), a KIND of weapon (scale 2: 60, 100; every thing made from that record or counted as it); or the whole group (scale 3: 90, 150).
- It opens the level, the stances, the techniques, the counter and the lines of THAT group with THAT weapon and gives nothing in another group; both
  can be learned, each is paid. Nodes: `named:<item>@<group>`, `named:fist@<group>`, `named:kind:<card>@<group>`.
- The groups offered for a weapon: every group or style that contains it (its groups, «Считается как», the lists of the styles; for the fists every
  record with `unarmed` and Contact). One group only: no question.
- Inside one way the level = the best of its nodes (named, kind, group); the basics never add up. The attack goes by ONE way: «Использовать как»
  names the ways with their levels, «Автоматически» = the way with the highest level. The -4 counts only for the way in use.
- An older hero: a node `named:<item>` (all groups of the thing) and the old node of unarmed combat stay as they are, with their levels.
- Tests (model/test_p102_ways, ui/test_p102_creation "clementine"): 150 training: fists in Mē liquescit, basics 50 -> level 4 there, Contact 0; staves
  as a kind, basics 100 -> level 4, 0 left; the whole group later for 150 does not make 8.

## Choosing the bonuses [OWNER, package 78]
- A free slot is chosen by the player in play (the grade was paid); a chosen one is changed or cleared only in the
  editor mode. Test: level 7, picks attack +1, crit +1, parry +1 -> attack +1, crit range one wider, parry +1; an expert
  pick before three specialist ones is refused; the same specialist bonus twice is refused below level 8.

## Mastery bonuses in the final numbers [OWNER]
- Weapon mastery bonuses stack with themselves by their own rules, then are added as FLAT to AC (parry), attack, damage.
- They change the FINAL durability (hardness) and HP of the item, not the value the author typed into the item.
- Item HP [OWNER, package 6]: the weapon's HP is stored as the CURRENT number; max = base + mastery HP + enchantment N
  (while activated). Broken (HP <= 50% of max, > 0): -2 to attack and damage with the weapon. HP 0: the weapon does
  not work. HP below 0: destroyed for good. Full rules: gear.md "Item HP".
  Durability: specialist +30%, expert +70% (they stack). Item HP: +1 per expert pick.
  Example: +30% and +70% picks -> +100% of the base durability.
  [OWNER, package 9] The percentages ADD (x2, not x1.3 x1.7) and apply after the enchantment: (base + 2N) * (100 + %).
  Only the item's MAIN attack record's group counts (gear.md "Order of item numbers").

## Notes
- This "qualification" is weapon level; item "Qualification N" in gear.md is a different mechanic (per-item, 50 training/level).
- Styles: similar branch rules; app can record one style per equipped weapon or two attack variants (progression.md).
- Crit range +1 per pick, at most 3 (specialist, expert, master) [OWNER, package 17, Q113]; keen doubles the base range.
- [OWNER, package 17] "Once per combat" picks (reroll one d20, free action "restore all balance", the first ranged
  attack can be parried) are USAGE CHARGES: max 1, recharge at the end of combat; owner kind "pick", id
  "<weapon node id>:<slot>" (spend_charge / set_charges / restore_charges). restore_all_balance(pick_id) spends the
  charge and sets the balance to its max (no dice, nothing else; refused while a block_restore covers the balance,
  Q128). The app tracks abilities and never rolls dice.
- [package 25 E] The stored-only picks "one attack per turn without the [attack] tag", "ignore the first
  vulnerability in a fight" and "ignore 20% cover" are shown as available abilities in the attack and defense
  views. "Ignore the first vulnerability in a fight" is once per fight: a usage charge (max 1, recharge at the end
  of combat). No numbers change.

## A group as a gift [OWNER 2026-12-25, package 87C G5]
- "You get a group at Опытный": below 4 it becomes 4; 4 or more: +2 grades (4 -> 6, 6 -> 8). "Up to X" is the limit of the
  result: 8 with the limit 9 -> 9; a level above the limit is never lowered. "You raise it to Специалист 2": up to 6, never down.
- The level = trained + given. Training goes on from the total and costs what the total costs; the gift taken away leaves what was
  trained. The professionalism of the classes uses the same rule (`wp/model/group_gift.py`): Опытный + Опытный = Специалист 2.

## The groups of Godbound [OWNER 2026-12-25, package 87D; the documents word for word: classes_src/weapons_godbound.txt]
- Ten groups (light blades, crossbows, polearms, spears and pikes, clubs and maces, thrown, picks and hammers, heavy blades, axes, bows)
  and the techniques of the common group «Контактное»: scale 3, difficulty 1, the mark Godbound. Other rule sets see none of them.
- A technique or a line of a group opens with its level and only with its weapon; one without a level works with every weapon of the
  group one is qualified with. The group from the catalog brings everything by itself.
- The dagger, the club, the staff and the light crossbow are ONE thing each: free in «Базовое/простое», with a level in their group.

### A weapon that changes with the level
A line may change the card of its weapon, for the attack with that group: finesse (light mace from Любитель, scimitar from Опытный),
double (staff from Опытный; below it one end only with that group), thrown 10 ft (light mace, Специалист 1), hardness 10 (heavy pick,
Эксперт 1), the dice 2d8 (greatsword, Мастер), one hand beside a shield (spear, Опытный), the whole Str in the second hand (spiked
gauntlets). The thing says which line gave it. The mastery percent of the hardness counts from the changed number.

### Bows for a Str
A composite bow is made for a Str modifier X, asked when it is taken: price 4 x (X + 1) or 6 x (X + 1) gold. The own Str modifier goes
to damage, at most X; own Str below X: -2 to hit. Example: Str +3 with X = 2: +2; X = 5: +3 and -2 to hit.
«Стрелковая позиция»: +2 / +2 while one has not moved in this and the last round.

## The common shop of Ranniag [OWNER 2026-12-27, package 93; the document word for word: classes_src/weapons_ranniag_common.txt]
Rule set Ranniag only. Twelve groups, difficulty 1, scale 3: Light blades, Thrown, Crossbows, Bows, Polearms, Spears, Contact (the common
one), Axes, Heavy blades, Hammers and picks, Staves, Chains and flails (`weapon_groups__ranniag.json`, ids `rn_...`). Levels are read by the
NAME: Novice 1, Pupil 2, Amateur 3, Experienced 4, Specialist 1 = 5, Specialist 2 = 6.
- A thing of two groups needs its own level in each. Goods of other shops of the same kind are used with the new group through its list.
- Crit of the table: "20+" = 20 x2, "19+" = 19-20 x2, "+4" = 20 x3, "+8" = 20 x4.
- A thing used with the group Thrown is thrown.
- Bows: a negative Str modifier counts to hit and to the damage (`weak_str`). The short bow at Novice: -2 instead of -4, range 20.
- Crossbows: loading 2 (light), 3 (heavy). Measured actions: 1 (light, Pupil), 2 (heavy, Specialist 2). Distant shooting (Amateur): range 60 / 80.
  Hold at gunpoint: 0 actions, 1 reaction, +2 to the next attack, adds up. Full draw (Experienced): the FIRST attack of the combat does
  maximal damage; it is a switch, on by itself.
- Harpoon (Experienced, 3 balance): attack and trip; the maneuver failed = -1 HP of the harpoon, a button.
- Battle axe (Experienced, 4 balance): +2 damage; missed = 1 vulnerability, a button.
- Longsword: hardness +3 against the damage of a parry. Pressing (Experienced): the row goes by -4.
- Greatsword from Specialist 2: S and B. A masterwork spear, short spear, longspear: crit from 19.
- Scythe: a failed check = -1 to its attacks till the end of the combat, adds up; at -4 it breaks (0 HP).
- Staff: two ends, no penalty for the missing feat; with Hammers a one-handed club 1d4 / 1d6.
- What the program cannot know (a check, a hit, a killed target) stands as words beside the throw.
