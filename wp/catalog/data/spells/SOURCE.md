# Source of the classic spell catalog (package 53)

- File: `classic.json` (2905 spells, module "classic", English texts; Russian later, in the Russian package).
- Built by `python Wp_claude/tools/build_spells.py` (download) or `--file PATH` (a local copy).
- Data: the community "Spells DB" table of Pathfinder 1e spells (pathfindercommunity.net, spell_full), as the file
  `spell_card_generator/spell_full.tsv` of the public repository github.com/SoongJr/spellcards-latex, branch main
  (commit c26f091e61a721bf559f534eb49c85578c728d86, 2025-10-08):
  https://raw.githubusercontent.com/SoongJr/spellcards-latex/main/spell_card_generator/spell_full.tsv
- Licence: the spell texts are Open Game Content under the Open Game License 1.0a (Paizo Pathfinder Roleplaying Game
  and its open supplements; each spell names its book in the field `book`). Product identity is not imported. The
  repository code that carries the file is MIT; only the data file is used.
- Downloaded: 2026-12-08.
- Circle = the sorcerer / wizard level, else the lowest class level (assumption, OPEN_QUESTIONS Q390). Mana cost
  empty = the circle table (RULES/classes_magic.md "Spell cost").
- `core.json`: the two old test samples (Light, Fire dart), unchanged.

# Package 57: spell statuses (circles 0-3) and psionic powers

## Spell status blocks: `classic.json` field status_block, `../statuses/spells_auto.json`
- Made by `python Wp_claude/tools/build_spell_statuses.py` from the OGL English text of the spells above (pattern
  rules; review list for the owner: `Wp_claude/tools/spell_status_review.md`). Every generated row: made "auto",
  marked "[авто, проверить]". Hand-made rows (made "hand", or the package 56 seeds without the field) are never
  overwritten; `build_spells.py` keeps the status blocks when it rebuilds the file.
- The OGL condition glossary (Pathfinder 1e Core Rulebook, Appendix "Conditions", Open Game Content): the seed
  conditions of `../statuses/classic.json` (package 56 + package 57: Shaken, Sickened, Dazzled, Blinded, Stunned);
  a debuff naming exactly one seeded condition gets that condition status.
- Ready structured data searched (package 57 Part 3a): the community "Spells DB" table has no effect data (only
  descriptor flags); the Foundry VTT Pathfinder 1e system (gitlab.com/foundryvtt_pathfinder1e/foundryvtt-pathfinder1,
  packs/buffs/spells: 72 spell buffs with "changes" = numbers to sheet targets) is licensed "software GNU GPLv3, game
  content OGL 1.0a" and uses Paizo's Community Use Policy; its buff records are a Foundry data format of the GPL
  software part, so the licence of the data is unclear: NOT imported, only noted (Q415).

## Psionic powers: `psionic.json` (287 powers, module "classic", source label "psionics")
- Built by `python Wp_claude/tools/build_psionics.py` (download) or `--dir PATH` (local copies of the four pages).
- Data: the System Reference Document v3.5 (Wizards of the Coast), Psionic Powers, as HTML pages of the mirror
  https://ics.upjs.sk/~novotnyr/adnd/srd/ (psionicPowersAtoC.html, psionicPowersDtoF.html, psionicPowersGtoP.html,
  psionicPowersQtoW.html), downloaded 2026-12-09. The same text: https://www.d20srd.org/srd/psionic/ .
- Licence: Open Game License 1.0a. The SRD legal page: "All of the rest of the SRD is Open Game Content"; its Product
  Identity list (Dungeons & Dragons, D&D, ..., beholder, gauth, ..., githyanki, githzerai, mind flayer, illithid,
  umber hulk, yuan-ti) names no psionic power; none of those words occurs in the imported texts (checked).
- Discipline = the school of the catalog spell (field discipline: clairsentience 43, metacreativity 32,
  psychokinesis 39, psychometabolism 64, psychoportation 41, telepathy 68). Circle = the lowest level of the Level
  line (Q413). Mana cost empty = the circle table; the SRD power points stay as the field power_points (Q414).
