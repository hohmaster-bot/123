"""Break registry: package 41 (P1 the generic form model and the sheet editor; later parts add their entries)."""
M1 = ("model/test_pkg41a.py",)
UI1 = ("ui/test_p41a.py",)
FM = "wp/app/forms.py"

ENTRIES = [
    # ------------------------------------------------------------ P1 form engine, sheet editor (decisions 1-3)
    dict(id="p41-form-int", file=FM, old="        if not _INT.match(raw):\n            raise FormError(\"form.bad_int\"",
         new="        if False:\n            raise FormError(\"form.bad_int\"", suites=M1 + UI1,
         rule="decision 2: invalid input is never saved (a whole number)"),
    dict(id="p41-form-limits", file=FM, old="        if (field.low is not None and v < field.low)",
         new="        if False and (field.low is not None and v < field.low)", suites=M1,
         rule="decision 3: whole numbers keep their data limits"),
    dict(id="p41-form-formula", file=FM, old="            cf.validate(raw)\n", new="            pass\n", suites=M1,
         rule="decision 3: a formula goes through the formula checker"),
    dict(id="p41-form-enum", file=FM,
         old="        if raw not in (field.choices or ()) and raw != text(field):", new="        if False:",
         suites=M1, rule="decision 3: an enum value must be in its list"),
    dict(id="p41-form-types", file=FM, old="    elif t is int:\n        k = INT", new="    elif t is int:\n        k = TEXT",
         suites=M1, rule="decision 3: the kind of a field comes from the stored type"),
    dict(id="p41-form-allfirst", file=FM, old="    values = parse_all(fs, raws)\n    if form == SHEET:",
         new="    values = {}\n    for f in fs:\n        try:\n            values[f.key] = parse(f, raws[f.key]) if f.key in raws "
             "else f.value\n        except FormError:\n            pass\n    if form == SHEET:", suites=M1,
         rule="decision 2: one invalid field -> nothing saved"),
    dict(id="p41-sheet-ability", file=FM, old='            out.append(("edit_ability", {"name": a, f: v}))',
         new="            pass", suites=M1 + UI1, rule="decision 1: the stats are edited (edit_ability)"),
    dict(id="p41-ui-gate", file="wp/ui/form_dialog.py",
         old='    if not getattr(win.session, "editor_mode", False) or', new="    if False or", suites=UI1,
         rule="decision 2: the new editors open only in the editor mode"),
]
M2 = ("model/test_pkg41b.py",)
UI2 = ("ui/test_p41b.py",)
ENTRIES += [
    # ------------------------------------------------------------ P2 taken records (decision 1)
    dict(id="p41-record-nested", file=FM, old="        top[head] = _nested(base, key, v)", new="        top[head] = v",
         suites=M2, rule="decision 1: charges max / recharge of a taken record (a nested field) are edited"),
    dict(id="p41-record-empty", file=FM, old="        opt = opt or inner is not t", new="        opt = opt",
         suites=M2 + UI2, rule="the empty charge fields of a record without charges stay empty"),
    dict(id="p41-record-one-step", file=FM,
         old='    return [("edit_entry", dict(top, collection=form, oid=oid))]',
         new='    return [("edit_entry", {k: v, "collection": form, "oid": oid}) for k, v in top.items()]', suites=M2,
         rule="decision 2: one edit of a record = one command (one undo step)"),
    dict(id="p41-ui-edit-visible", file="wp/ui/tab_pages.py",
         old="        for k in (REMOVE, EDIT) + self.EDITOR_ACTIONS:", new="        for k in (REMOVE,):", suites=UI2,
         rule="decision 2: Edit and New drive only in the editor mode"),
    dict(id="p41-ui-drive-form", file="wp/ui/tab_pages.py",
         old='                return open_form(self.block.win, "drives", did, title=self._tr("tabs_page.edit_record"))',
         new="                return None", suites=UI2, rule="decision 1: a new drive opens its form"),
]
M3 = ("model/test_pkg41c.py",)
UI3 = ("ui/test_p41c.py",)
CC = "wp/catalog/catalog_cmds.py"
CF = "wp/app/catalog_files.py"
ENTRIES += [
    # ------------------------------------------------------------ P3 catalog entries (decision 1)
    dict(id="p41-cat-into-file", file=CC, old="    new = _into(_with_user(new, replace(new.user, counter=counter)), eid, path)",
         new="    new = _with_user(new, replace(new.user, counter=counter))", suites=M3,
         rule="decision 1: a new entry goes into the chosen user file"),
    dict(id="p41-cat-label", file=CC, old="    sources[eid] = next(p.label_id() for p in layers.user.parts if p.path == path)",
         new="    pass", suites=M3, rule="decision 1: a new entry of file A is listed under the source A"),
    dict(id="p41-cat-user-only", file=CC, old="    if user_only and layer != cs.USER:", new="    if False:",
         suites=M3 + UI3, rule="decision 1: Delete only user entries; a shipped entry is overridden / reset"),
    dict(id="p41-cat-dup-file", file=CC, old='    path = layers.user.entry_files.get(eid, "")', new='    path = ""',
         suites=M3, rule="a copy stays in the file of its source"),
    dict(id="p41-cat-rename", file=CF, old="        if eid in taken:", new="        if False:", suites=M3,
         rule="decision 1: an imported id already present is renamed (nothing asked)"),
    dict(id="p41-cat-export", file=CF, old="        cs.atomic_write(dest, cs.dumps(replace(cat, path=dest)))",
         new="        cs.atomic_write(dest, cs.dumps(replace(cat, path=dest, entries=())))", suites=M3,
         rule="decision 1: export / import of a whole user file round trip"),
    dict(id="p41-ui-cat-edit", file="wp/ui/tab_catalogs.py",
         old='            return open_form(win, "catalog:" + row.kind, row.id, title=self._tr("tabs_page.catalogs.edit_entry"))',
         new="            return None", suites=UI3, rule="decision 1: Edit opens the form of a catalog entry"),
]
