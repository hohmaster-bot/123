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
    dict(id="p41-form-enum", file=FM, old="        if raw not in (field.choices or ()):", new="        if False:",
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
