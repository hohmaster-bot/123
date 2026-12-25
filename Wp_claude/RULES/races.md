# Races [OWNER, package 36]

Source texts of the owner: Wp_claude/RACES_SOURCE.md (12 races of two game modules). Nothing about a race, class,
weapon group or module is written in code: a race is catalog data (since package 40 a ready pack of race abilities; the kind races is retired: ARCH/rules_archive.md), every entry names its module.

## What a race stores [OWNER, decision 1]
- Only what affects the character: name, stat changes, HP, speed, abilities (name, text, effects, price, charges,
  triggers), languages, type tags. NO general description.
- A feat "whose prerequisites you meet" is plain text on the ability; prerequisites are never checked (decision 2).
- Narrative abilities with no mechanics are text only (decision 5), e.g. "does not lower morale from crits and pain".

## Taking and changing a race [OWNER, decision 15]
- Taking a race copies its entries into the character, each with the source "race:<id>". Stat changes and HP are
  EFFECTS of the race, never edits of base values.
- Changing a race: retired in package 40 (decision 4; the old text in ARCH/rules_archive.md); see "Package 40".
- A catalog change never changes the copies already taken.

## Paid traits and chains [OWNER, decision 9]
- A paid race trait (fly for 600 training, then good flight for 300; swim; a drawback buy-out) is an ordinary ability
  of the race with a price in training, taken by the normal purchase. A chain = two abilities, the second needs the
  first. Training spent is never refunded automatically (the owner adds training by hand in the editor if needed).
- Mordon histories (6 types by d20) are six separate abilities; the player takes the one the roll gave; the d20 table
  is in the hint text. The program never rolls (decision 11).

## Languages [OWNER, decision 16]
- A race gives known languages: the first is the native one (free), the others are known, not native
  (training.md "Languages").

## Movement [OWNER, decision 10]
- The speed cell shows the land speed; the other modes (fly with a quality text, swim, climb) come from abilities /
  effects (move:<mode>, feet) and are listed on hover. Feet only.

## Combat pressure [OWNER, decision 4]
- Combat pressure IS the morale scale -10..+10 of the core.

## Tests
- Every race of RACES_SOURCE.md: a character with the race, hand numbers of the stats, HP at level 1, speed and two or
  three key effects (tests/model/test_races36.py).

## Package 37 [OWNER, decisions 2-6]
- Narrative abilities (resurrect, prophecy, possession ...) are only text on the ability.
- Copying (White maiden) and Universality (humans) are abilities WITHOUT effects: the player takes any feat / racial
  ability from the catalog as usual and links it to them with "held by".
- BP spent by an ability with "restore only by the long rest" (Ankalian Adrenaline) stay missing after a short rest.
- Ragmal mana training is a catalog training (see training.md).
- Package 37 P2 (the 12 races done properly):
  - A charged racial status (Dance with blades, Shadow of Santerra, Eradication of filth) follows its race ability:
    Dance comes back at every combat start, Shadow and Eradication after the long rest. Test: Dance 1 -> 0 -> 1 at
    the next combat; Shadow 2 -> 1, the short rest keeps 1, the long rest -> 2.
  - Heavy swing (Ragmal): 2 temporary HP; Dragon tail (Rahim): -2 AC (the tail itself: combat.md "Natural attacks"). [OWNER
    package 44, decision 2, closes Q286] Both last "until the start of his next turn": the player removes the status
    by hand (its Off button) at the start of his next turn; if he forgets, it ends by itself after the SECOND zero
    initiative (duration 2 ticks); it does not stack with itself; used again while active, the duration is 2 again
    (data: full_ticks 2 + the status flag refresh_on_reuse). Tests: on -> 2 temp HP; one tick -> still on; two -> gone;
    a second use while active -> still 2 temp HP (not 4).
  - Hunt for incarnations (Ragmal): every use costs 4 mana and adds +1 fire or acid damage (cumulative) until the end
    of combat. Test: mana 9 -> 5 -> 1, damage +1 then +2, 0 after the combat. One press pays and adds (package 90; it was
    two buttons, and the button of the statuses was free).
  - Mordon type 5: -4 on the first five attacks of each combat = 5 charges of the history, one spent per attack,
    refilled at the combat start; the buy-out removes the -4. Type 2: no wound penalty = no pain penalty.
  - Lomit Adaptation: one level higher for the comfort exchange and Attention (level 2: 20 instead of 15, Attention 2).
  - Ulstanger Rage: +1 damage per pain on melee attacks only. Northerner: see "Package 38" (the package 37
    placeholder note is in ARCH/rules_archive.md).
  - Races with "two city languages": the text "choose two languages of the region" (added by hand).

## Package 38 [OWNER, decisions 1-6]
- Mordon type 2 Wall of Bones: "no wound penalty" = no penalty from pain (pain and OT still accrue). It gets the feat
  Toughness for free, held by the ability. Drawbacks, bought out for 300 training: -4 CMD; bleeding hits x2 (NOT
  computed: the player sets the bleeding; the program shows the reminder "bleeding x2" while a bleeding status is
  active). [OWNER 2026-12-23] Wall of Bones does NOT change the comfort per fight (that drawback is only Banner of
  Blood). Tests: |morale| 5 -> comfort 4.
- Ulstanger Northerner: takes the real feats Endurance and Toughness (catalog.md "Feats") and links them (held by).
- Mordon type 5: the reroll once per long rest is its own charge (1, refilled by the long rest), separate from the
  -4 counter of 5 charges (buffs.md "Rerolls").

## Package 39 [OWNER, decision 7]
- [OWNER 2026-12-23] ONLY Mordon type 3 Banner of Blood: comfort per fight 1 less and at most 3 (two const effects);
  its buy-out (400 training) gives the normal comfort per fight back. Tests: |morale| 2 -> 0, 5 -> 3; bought out
  2 -> 1, 5 -> 4.

## Package 39 [OWNER, decision 4]
- Every race ability is its own catalog entry (type "race abilities", file race_abilities/<module>.json of the same
  source as its race; field race = the race id, shown in the catalog list). The race entry lists its abilities by
  reference. No number or text of an ability changed in the move (77 abilities: Ranniag 65, Godbound 12).
- The player takes only the abilities he wants from the catalog (e.g. only Mordon type 5) or a whole race pack
  ("Package 40"); abilities of another race may be taken too (Copying / Universality). A taken ability has the
  source race:<its race>. (The package 39 text on taking / changing the whole race: ARCH/rules_archive.md.)
- Old saved characters load unchanged: a taken race keeps its snapshot with the abilities as they were.

## Package 40 [OWNER, decisions 1, 2]
- The catalog holds SINGLE abilities only. The base of a race is split into ability entries, one per base part the
  race data holds, named "<race>: <part>" (stats, HP, other race effects such as Ragmal mana, speed, languages with
  the race text, type tags), field race = the race id, in the race abilities file of the same source. A race entry is
  only its name and the list of its abilities (moved once by Wp_claude/tools/split_race_bases.py; no number changed).
- Every ability carries everything it needs: taken alone it brings its own statuses, charges / usage, pools,
  rerolls, quirks, languages, speed and granted feats (Dance with blades: its status, refilled at every combat start;
  Dynamo: the static pool; Principledness: the maiden principle quirk). A record whose id the character already has
  is not added twice. Taking every ability a race gave before gives exactly the old totals.
- [decisions 3, 4] The race is a free NAME the player writes (the Race tab: the name field, journal, undo); there is
  no race list to choose from and no take / change race. The Race tab lists the race abilities the character has,
  grouped by their source race:<id>. Every shipped race is a READY PACK (catalog.md "Ready packs") of the abilities
  the race gave when taken (the base parts and the free abilities); taking a race pack sets the race name to the
  pack name. Priced traits, buy-outs and the Mordon histories stay single entries. Renaming the race keeps every
  ability. A character saved before loads with its race as its race name and its abilities and numbers unchanged.
