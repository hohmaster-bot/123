# Which rules are in force [OWNER, package 78]

## Where rules live
| Place | What it is |
|---|---|
| `RULES/*.md` | the rules in force |
| `RULES/classes_src/` | class texts of the owner |
| `RULES/owner_docs/` | OLD documents of the owner: words of the interface only |
| `ARCH/questions_archive.md`, `ARCH/decision_log.md` | history: questions and answers |
| `OPEN_QUESTIONS.md` | not decided yet |

## When two places differ
1. The newest dated [OWNER] line.
2. Then `RULES/*.md`.
3. Then `RULES/classes_src/`.
4. `RULES/owner_docs/` is never a source of a rule by itself. A rule found ONLY there is NOT in force: ask (a Q line in
   `OPEN_QUESTIONS.md`).

## Cancelled -> now
| old | now |
|---|---|
| D1 "no migrations, ever" | files of a released version open in every later one: only add, upgrades in one place (ARCH/compat.md) |
| one level below the required mastery: -2 | not qualified = -4 and no free attacks; nothing in between (weapons.md) |
| catalog: weapon groups are not taken (greyed), "no weapon group mechanics" | weapon groups can be added and trained (weapons.md "Training any group"); classes: classes.md |
| a free hand gives +1 parry (owner_docs/combat_inventory.txt) | no bonus; parrying with a hand = «Урон в баланс» (combat.md "Empty-hand parry") |
| parrying with a weapon = «Урон в баланс» (package 78) | the damage goes into the weapon: -1 HP of it for every full hardness (package 93, combat.md "Empty-hand parry") |
| quick rings are not built (a record of package 76) | a mistake of the record: the radial menu IS wanted, package 79 |
| "The UI is not built yet" (AC ladder) | built |
| weight in litres or "L" | балк, «б» (gear.md "Weight", package 72); the numbers are the same |
| making a known language native: no command | the command exists (make_language_native) |
| [package 16] the iterative penalty is count x step: the fourth attack -15 | +0, -5, -10, -20 and -20 for every later one (owner 2026-12-22; combat.md "Attack tag and iteration") |
| [package 77] a weapon without a record uses its first weapon group | the way with the highest level; the player chooses it in the item (combat.md "Attack records") |
| the classes Mekhanik, Skaut, Rejndzher belong to Godbound | every class is offered in all three rule sets (package 93; classes.md) |
| the Rejndzher casts with mana in every rule set | by its level 4 ability: mana in Godbound, slots in Klassik and Ranniag (package 93; classes.md) |
| the general melee / ranged numbers have no size | the size counts there too (package 93, Q663; combat.md) |

| the light crossbow, the dagger, the club, the staff, the fist of the common list in Ranniag | in Ranniag the goods of the common shop stand in their place (package 93, weapons.md "The common shop of Ranniag") |
