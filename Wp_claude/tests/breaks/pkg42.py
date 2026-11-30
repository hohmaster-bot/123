"""Break registry: package 42 (P1 list / table fields of the form engine; later parts add their entries)."""
M1 = ("model/test_pkg42a.py",)
UI1 = ("ui/test_p42a.py",)
FT = "wp/app/form_tables.py"
FM = "wp/app/forms.py"

ENTRIES = [
    # ------------------------------------------------------------ P1 list / table fields
    dict(id="p42-table-cell", file=FT, old="            v = fm.parse(c, cell)\n", new="            v = cell\n",
         suites=M1 + UI1, rule="P1: every cell of a table row is checked like a field"),
    dict(id="p42-table-check", file=FT, old="        why = _check(tdef, rec)\n", new="        why = None\n",
         suites=M1, rule="P1: a trigger row must fit the trigger vocabulary (action / command)"),
    dict(id="p42-table-keepid", file=FT, old='        base = old.get(str(raw.get(ID, "") or ""))\n',
         new="        base = None\n", suites=M1, rule="P1: an edited row keeps its id and its other fields"),
    dict(id="p42-table-default", file=FT, old='                elif k in rec or v not in ("", 0, False):',
         new="                else:", suites=M1,
         rule="P1: a default value is not written into a catalog row key that was absent"),
    dict(id="p42-table-kind", file=FM, old="    tab = _table(session, form, key, value)\n    if tab is not None:\n        return tab\n",
         new="", suites=M1 + UI1, rule="P1: a field declared in forms.json tables is a table"),
    dict(id="p42-form-plain", file=FM,
         old="    changed = {k: v for k, v in values.items() if _plain(v) != _plain(before.get(k))",
         new="    changed = {k: v for k, v in values.items() if v != before.get(k)", suites=M1,
         rule="P1: a catalog form saved untouched runs nothing (a stored tuple = the list of the form)"),
    dict(id="p42-form-schema-int", file=FM, old="    return {k: int(v) if k in ints and isinstance(v, str)",
         new="    return {k: v if k in ints and isinstance(v, str)", suites=M1,
         rule="P1: a whole number chosen from allowed values is stored as a number"),
    dict(id="p42-core-trigger", file="wp/commands/edit_cmds.py", old="        why = tg.check(t)\n",
         new="        why = None\n", suites=M1, rule="P1: edit_entry refuses a trigger outside the vocabulary"),
    dict(id="p42-ui-table", file="wp/ui/form_dialog.py",
         old="            if isinstance(w, TableField):\n                out[key] = w.rows()\n",
         new="            if isinstance(w, TableField):\n                out[key] = []\n", suites=UI1,
         rule="P1: the table widget gives its rows back to the form"),
]
