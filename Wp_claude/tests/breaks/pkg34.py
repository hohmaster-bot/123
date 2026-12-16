"""Break registry: package 34 (sources of every number, the Parameters / AC blocks, the small window; the statuses
block and the combat tab of part 2 add their entries below)."""
M = ("model/test_pkg34.py",)
L = ("storage/test_ui_logic34.py",)
UI = ("ui/test_screen34.py",)
L2 = ("storage/test_ui_logic34b.py",)
UI2 = ("ui/test_combat34.py",)

ENTRIES = [
    dict(id="p34-manual-effects", file="wp/model/source_row.py", old="        if r.on and target:",
         new="        if False:", suites=M, rule="owner 1A: a manual source row changes the number"),
    dict(id="p34-off-row", file="wp/model/source_row.py", old="        if r.on and target:", new="        if target:",
         suites=M, rule="owner 1A: a switched-off source row does not count"),
    dict(id="p34-stacking", file="wp/model/sources.py", old="    flags = [b.btype in bo.ADDING_TYPES for b in bonuses]",
         new="    return [True] * len(bonuses)", suites=M, rule="buffs.md: bonuses of one type do not stack"),
    dict(id="p34-editor-gate", file="wp/app/session.py",
         old="        if not self.editor_mode and (command in source_cmds.EDITOR_ONLY + remove_cmds.EDITOR_ONLY",
         new="        if False and (command in source_cmds.EDITOR_ONLY + remove_cmds.EDITOR_ONLY", suites=M + UI, rule="owner 1A: outside the editor mode the sources are read-only"),
    dict(id="p34-view-editable", file="wp/app/views.py",
         old='    out["editable"] = bool(getattr(session, "editor_mode", False)) and out["editable_target"]',
         new='    out["editable"] = out["editable_target"]', suites=M + UI,
         rule="owner 1A: the view is read-only outside the editor mode"),
    dict(id="p34-general-attack", file="wp/model/screen_view.py", old='    return stg.value(ch, "attack_" + kind)',
         new="    return 0", suites=M, rule="pkg 34: manual rows of the general attack numbers count"),
    dict(id="p34-ac-split", file="wp/model/sources.py",
         old="        v = int(value) - (on_sum if layer == bo.FLAT else 0)", new="        v = int(value)", suites=M,
         rule="owner 1A: the AC rows add up to the cell (manual rows shown apart from the flat layer)"),
    dict(id="p34-temp-read-only", file="wp/commands/source_cmds.py", old="    if not sr.target_of(number)[0]:",
         new="    if False:", suites=M, rule="pkg 34: temp HP sources are read-only (no effect target)"),
    dict(id="p34-load-border", file="wp/ui/params_logic.py", old="    if carried <= light_max:",
         new="    if carried < light_max:", suites=L, rule="gear.md: up to the light limit = light"),
    dict(id="p34-load-max", file="wp/ui/params_logic.py", old="    if carried <= heavy_max:",
         new="    if carried < heavy_max:", suites=L, rule="gear.md: up to the maximum = load"),
    dict(id="p34-overload-red", file="wp/ui/params_logic.py",
         old='        return ("load.of", (ld["carried_l"], ld["heavy_max_l"]), "load." + cat), (OVER if cat == OVER else "")',
         new='        return ("load.of", (ld["carried_l"], ld["heavy_max_l"]), "load." + cat), ""', suites=L + UI,
         rule="gear.md: overload is shown red"),
    dict(id="p34-ac-shield", file="wp/ui/params_logic.py",
         old='                          labels.get(c, "ac_cell." + c), bool(d.get("shield")))',
         new='                          labels.get(c, "ac_cell." + c), False)', suites=L + UI,
         rule="UI_WISHES 7: the shield cells are marked"),
    dict(id="p34-click-sources", file="wp/ui/screen_blocks.py",
         old="        return open_sources(self.win, nid) if self.win is not None else None", new="        return None",
         suites=UI, rule="owner 1A: a click on a number opens its sources"),
    dict(id="p34-adapt-captions", file="wp/ui/board.py",
         old="                b.set_fold(frozenset(step[\"fold\"]), bool(step.get(\"one_row\")))",
         new="                b.set_fold(frozenset(), False)",
         suites=("ui/test_p70e.py",), rule="UI_WISHES 12, package 70: in a small window the secondary things fold"),
    # ---------------------------------------------------------------- part 2: statuses, reminders, combat tab
    # p34-filter-active / -fav retired in package 72: the filter is by source kind (p72-filter-kind).
    dict(id="p34-smallest", file="wp/ui/combat_logic.py", old="    return min(free) if free else None",
         new="    return max(free) if free else None", suites=L2, rule="combat.md: the smallest free square goes first"),
    dict(id="p34-grid-clamp", file="wp/ui/combat_logic.py", old="    n = max(lo, min(hi, int(cells or lo)))",
         new="    n = int(cells or lo)", suites=L2, rule="UI_WISHES 9: the quick grid has 4-16 cells"),
    dict(id="p34-notes-kept", file="wp/app/session.py", old="            self.notes = self.notes + new",
         new="            self.notes = self.notes", suites=UI2, rule="owner: one-shot reminders stay until dismissed"),
    dict(id="p34-status-toggle", file="wp/ui/status_list.py",
         old='            return self.run("remove_status", sid=it.key)      # at once',
         new='            return self.run("activate_status", sid=it.key)      # at once', suites=UI2, rule="buffs.md: a buff is switched on / off"),
    dict(id="p34-square-spend", file="wp/ui/combat_tab.py", old='            b.setProperty("spent", bool(spent))',
         new='            b.setProperty("spent", False)', suites=UI2,
         rule="combat.md: spent squares are greyed (pkg 35: still clickable, a click returns one)"),
    # p34-placeholder-tab retired in package 52: every tab has content now (the Class tab was the last placeholder),
    # so no window tab can show the placeholder any more (ui/test_combat34 c-tabs checks the Class tab has none).
    dict(id="p34-quick-cells", file="wp/app/session.py",
         old='        return {"cells": int(prof.get("quick_cells") or 0),', new='        return {"cells": 0,', suites=UI2,
         rule="UI_WISHES 9: the quick grid size from the profile"),
]
