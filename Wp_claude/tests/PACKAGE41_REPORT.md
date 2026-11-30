# Package 41 report - "edit anything": the generic form editor, the sheet, taken records, catalog entries, rule constants, pools / attacks, training buttons

Parts P1-P5; one section per part under each fixed heading. Owner away: choices not in RULES / UI_WISHES / the package
text are written as open questions (Q315 and later).

## Done
- P1 (the generic form engine and the sheet editor; decisions 1-4, D40):
  - wp/app/forms.py (Qt-free): the fields of a form come from data (wp/app/data/forms.json: the field names of the
    sheet and of each record form, enum / catalog-reference sources, long texts, limits; catalog_schemas.json for
    catalog entries); the kind from the stored type (typecheck hints): int with limits, number, text, long text,
    formula (the formula checker), bool, list of texts, enum, reference (a chooser of catalog ids). parse() checks a
    field and gives the message key; plan() checks EVERY field first and turns the changed ones into commands;
    apply() runs them (journal, undo).
  - wp/ui/form_dialog.py: one dialog for every form (the widget by the field kind; a bad field shows its message,
    nothing is saved). Menu Character > "Лист персонажа..." (only in the editor mode): the name (the file name), the
    six stat bases, level, size, base speed, training points, OT, attention, comfort max bonus, base slots, hit die,
    HP / balance / BP bonuses, reactions, OV, add experience, languages. Shot tests/ui_shots/sheet_editor_dark.png.
  - Q307 closed (decision 4; the data has Azana HP +12).

## Tests and breaks
- P1: run_all: suites 123, passed 121, failed 2 (TRANSLATION_TODO.md not regenerated; a
  number 4 (text box lines) in form_dialog.py -> moved to forms.json long_text_lines) -> run again: suites 123,
  passed 123, failed 0. break_check p41: entries 8, caught 8, missed 0. New suites model/test_pkg41a.py (12 cases),
  ui/test_p41a.py (3); 8 breaks.

## Changes to old rules
- P1: none in RULES. New data file wp/app/data/forms.json; new decision D40.

## Assumptions
- P1: Q315 (the new editors only in the editor mode; the gate is in the UI), Q316 (the name = the file name, no undo;
  "add experience"; languages as a list; one undo step per changed command; enum values show their ids).

## Open questions (ids)
- P1: new Q315, Q316; closed Q307.
