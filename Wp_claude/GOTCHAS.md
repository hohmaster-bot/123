# Gotchas - do not do X, it breaks Y
One line each. Remove a line when the cause is fixed and covered by a test.
- Legacy tkinter code (repo root, reference only): its known traps moved to archive/gotchas_legacy.md (package 51).
- Never write migration code (D1).
- New core: every refusal is `CommandError(text, reason_id, values=...)`; a test checks every raise has a reason.
- New core: views must never raise on a broken formula (it counts as 0); stored maxima (mana, slots) stay base values,
  effects are added on read, bridges write back the current only.
- New core: a rule number is never written in code: rd.ref / rd.const / rd.default (ARCH/constants.md); the UI
  reads views of a character inside `with rd.using(ch):` or it sees the table defaults, not the character's overrides.
- New core: a stat:<id> effect reads the STORED scores (sheet_targets.base_context), never ability_mod: no loops.
- Caster types are "mana" / "slots" (magic.MAGE == "mana"); "mage" is not one (Klementin could not cast before
  package 51). The class record caster wins over Character.caster (classes.caster).
- A new Character menu action gets its enabling in menus.update_enabled (run after every command), not only in
  retranslate, or it stays grey until the language / editor mode changes.
- Buttons that are built anew: call components.drop_focus(holder) before removing them, else the focus jumps to a
  button further down and its scroll area follows (package 85: the list of attacks ran to its end after a press).
