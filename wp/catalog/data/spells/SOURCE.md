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
