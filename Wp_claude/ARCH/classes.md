# Class system v0, undo, drives (D27, package 25)

- Catalog kind `classes` (`wp/catalog/data/classes.json`, three SAMPLE entries; schema in catalog_schemas.json).
- `set_class(class_id, catalog)` copies the entry into `Character.class_info` (ClassInfo, `wp/model/class_types.py`);
  `class_id` "" = no class. `wp/model/classes.py` is the only reader: `bab`, `save_base`, `hit_die`, `divine`,
  `spellbook`, `own_professionalism`, `class_skills`. Precedence: no class -> the typed values (Character.bab,
  save_base); class -> `bab_override` / `save_override` when set, else the class formulas (constants `class.*`,
  ASSUMPTION Q167).
- Undo / redo: `Session.undo()` / `redo()`; the stack holds (Character before, command), bounded by the app setting
  `undo_depth`; commands in `wp/app/data/undo.json` are skipped; open / new clear both stacks; a new command clears
  redo; the journal gets "undo" / "redo" lines; the result has the command's topics. States are frozen and share
  their unchanged parts (no copies; `tools/bench.py` prints dispatch + undo + redo).
- Drives: `Drive.level_notes` ({"0".."5": text}) and `Drive.principle`; `notebook_cmds.drive_view` adds `note`
  (of the current level) and `principle_missing` (level >= `narrative.principle_min_level`, empty principle).
- Qualification abilities of items (package 43, was hidden properties): ARCH/mechanisms.md#qualification-abilities.
- Pick flags: `wp/model/pick_flags.py`; spell damage: `Spell.damage` (SpellDamage), `wp/model/spell_damage.py`.

## Class catalog (package 45, D-C1 / D-C2)
- The shipped classes Колдун, Волшебник, Отступник (classes.json; the 3 SAMPLE entries stay: older tests use them) are
  taken from the catalog (catalog_add kind classes, or the pack "<Класс>, уровень 1 (база)"): the same set_class
  snapshot; another class is refused (class_other), the same skipped. `ClassInfo.typed_numbers` = BAB and saves are the
  typed values (D-C1). New ClassInfo fields: professionalism_text, module, spells_known (package 46, owner Q337:
  class_skills, skill_points, proficiency removed).
- Class abilities: kind class_abilities (`wp/catalog/class_catalog.py`), feats with the source class:<id> and the
  fields group / pick / min_level / class_level / numbers (ClassNumber) / excludes / option (package 46: the choice
  option an ability is cut from; one pack of kind class_option per option); `wp/model/class_view.py` (view
  `class`: head, abilities, groups, numbers, warnings). Full description: ARCH/mechanisms.md#class-catalog.
- Adding a new class from an owner text: the repeatable steps, the checklist and the self-review table are in
  ARCH/class_playbook.md (package 48); the helper `python Wp_claude/tools/class_check.py <class id>`.
