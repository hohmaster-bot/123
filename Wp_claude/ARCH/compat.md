# Files that later versions can open (D1, package 80; owner 2026-12-22)

Every file a RELEASED version wrote opens in every later version. Files made before the release are not looked after.

## Rules for every later package
1. ONLY ADD. A saved record, field, catalog id, setting, command name, cell kind or key action is never removed,
   renamed or retyped. A new record field has a default. Frozen list: `tests/compat/schema_1.json`; its test
   `core/test_p80_compat.py`.
2. A catalog entry that goes away: its id to "retired" of the catalog file, a new id (if any) to `meta.moved`
   ({old: new}). Taken things are copies on the sheet, so a sheet never depends on the entry.
3. A format really has to change: a step in `wp/storage/upgrades.py` ({kind: {from version: function}}), then raise
   the number (character `VERSION`, catalog / settings `FORMAT`). NO other place converts anything.
4. The version of the program = the date, `wp/version.py` (the build writes its own). A release raises it.

## Files of a newer version (an older program meets them)
- Every written file has "app". A character file with a newer "app" / "version", or unknown fields or record types,
  is never written over: message, "open a copy" -> `<name> (old version)` (`character_io.NewerFile`).
  No "app" (made before the release) = unknown fields dropped silently.
- Settings and own catalogs: read as far as possible; copied to `<file>.newer-<date>` before the first write
  (`wp/storage/newer.py`); the same for a file that cannot be read at all.
- A code `WFC2:` and later: "update the program".

## The data folder
`version.txt` holds the last version that ran. Another one -> characters and settings are copied to
`backup-before-<version>/` before anything is read; the last 3 stay (`wp/app/upkeep.py`).

## The day of a release
    python Wp_claude/tools/make_compat.py --release
makes the frozen list and the samples `tests/compat/release_1/` anew; run the tests, commit. A later release adds
`release_2/` and `schema_2.json` beside them (the older ones keep being tested): copy the test's cases for them.

## Drafts of new characters (package 82)
A file kind of its own: `<characters>/drafts/<name>.json`, "format": "wipefinder.draft", "version", "app". The same
rules: only add fields and step fields (frozen list: "draft_fields", "draft_step_fields"), a missing field gets its
default (`creation_drafts.read`), a draft of a newer version is never written over.

## What the catalog learned since (package 87A2)
- A thing taken into a character is a copy. When a shipped entry gets a new field, `rules_data/entry_changes.json` holds the entry
  as it was; `storage/entry_fill.py` gives an older file the new value only where the old one is untouched.
- A settings file: `wp/settings/heal.py` is the ONE place where a field that is missing, of a wrong type or out of range becomes
  its default. Samples of every released version: `tests/samples_settings/` (add one with every release).

## The full samples (package 87B)
`Wp_claude/tests/samples_full/` = a character, the settings and an own catalog of every kind with EVERY stored field filled
with a value that is not its default (an empty strip in every sample once hid that a version wiped it). A new stored field:
run `python Wp_claude/tools/make_full_samples.py` and commit; tests/storage/test_p87b_full.py falls until then. The old samples
stay as they are.
