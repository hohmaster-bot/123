# The creation window (package 82; rules: RULES/creation.md)

## A draft is a list of choices (`wp/app/creation.py`, Qt-free)
- Plain data: name, rules, level, six scores before the race, rolled, hp_rolls (above level 1), training, money, notes,
  race {id, own}, class {id, own}, steps [{key, cmd, params, of, section}], drives, quirks, food.
- `build(draft, session)` makes a Character from nothing by the SAME commands the program uses. No second formula.
  Order: rule set, name, scores, race, class, level, level packs, training, money, steps, history, notes, food.
- Catalog entries are stored as `{"take": [kind, id]}`; ids made by earlier steps as `{"$ref": [key, collection, n]}`.
- A refused step stays, gives nothing, costs nothing (`Built.results[key]`). A choice of another race / class is refused.

## DraftSession (`creation_session.py`)
A Session over the real one (settings and catalogs shared, no files). `dispatch` records the step instead of changing
the character, then builds again; a new step that is refused is not recorded. The existing parts of the program (forms of
own entries, the mastery bonus window) work on it unchanged. About 30 ms for 60 purchases.

## Window (`wp/ui/creation_*.py`; data: `creation_view.py`, `creation_rows.py`, `creation_offers.py`, `creation_things.py`)
- `CreationWindow`: column of steps, pages `cw.Page` (build() again after every change; fixed head for the purse).
- Step 4 tiles and their commands: `creation.json` "tiles"; a test holds that every training record has one tile.
- Entry points: `creation_start.py` (menu, characters window, first start). Last command: `mark_created`
  (`creation_cmds.py`): training 0, the journal begins anew.

## Preview (`app/creation_preview.py`, `ui/creation_preview.py`)
Copies of settings and own catalogs and the character in `<data>/preview-tmp/`, a `MainWindow(preview=True)`: no key
filters, no Lite, file menu entries off, geometry not kept. Removed on leaving and before the next one.

## Drafts (`creation_drafts.py`)
`<characters>/drafts/<name>.json`, "format": "wipefinder.draft", "app", atomic save. Not listed as characters (only the
files directly in the folder are). A draft of a newer version is not written over. Compat: ARCH/compat.md.

## Tests
`core/test_p82_creation.py`, `ui/test_p82_ui.py`, breaks `pkg82.py`; the player: `walkthrough/p82_creation.py`
(1024 / 1366 / 1920, dark and light, every scale). The built program: `--selftest` makes a character in the window.

## Gifts of the GM (package 87B, instead of the switch of 87A2)
Only the creation window has them (owner, correction of 2026-12-25). A gift = a step of the draft with `"gm": true`
(`wp/app/creation_gifts.py`): the command runs inside `giving()` (`wp/commands/base.py`), where `pay_training` / `pay_money` take
nothing and `condition()` notes what is not met instead of refusing. Steps with gm are applied before the paid ones of their part, so
what is bought stands on the gift and costs by the level from which it goes. `gift_points` = training / money. Drafts of 87A2 (gm
steps, also `set_mastery`) open. Window: `wp/ui/creation_gift.py` (button, mark, list, small window). Create writes the note.
A ready character is changed for nothing by the editor mode: `wp/app/sheet_form.py`, forms.json "sheet", tests core/test_p87b_editor.py.

