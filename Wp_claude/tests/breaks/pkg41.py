"""Break registry: package 41 (P1 the generic form model and the sheet editor; later parts add their entries)."""
M1 = ("model/test_pkg41a.py",)
UI1 = ("ui/test_p41a.py",)
FM = "wp/app/forms.py"

ENTRIES = [
    # ------------------------------------------------------------ P1 form engine, sheet editor (decisions 1-3)
    dict(id="p41-form-int", file=FM, old="        if not _INT.match(raw):\n            raise FormError(\"form.bad_int\"",
         new="        if False:\n            raise FormError(\"form.bad_int\"", suites=M1 + UI1,
         rule="decision 2: invalid input is never saved (a whole number)"),
    dict(id="p41-form-limits", file=FM, old="        v = int(raw)\n        if (field.low is not None and v < field.low)",
         new="        v = int(raw)\n        if False and (field.low is not None and v < field.low)", suites=M1,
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
    dict(id="p41-sheet-ability", file='wp/app/sheet_form.py', old='            out.append(("edit_ability", {"name": a, f: v}))',
         new='            pass', suites=M1 + UI1, rule="decision 1: the stats are edited (edit_ability)"),
    dict(id="p41-ui-gate", file="wp/ui/form_dialog.py",
         old='    elif not getattr(win.session, "editor_mode", False) or', new="    elif False or", suites=UI1,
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
         old='    out = [("edit_entry", dict(top, collection=collection_of(form), oid=oid))] if top else []\n',
         new='    out = [("edit_entry", {k: v, "collection": collection_of(form), "oid": oid}) for k, v in top.items()]\n', suites=M2,
         rule="decision 2: one edit of a record = one command (one undo step)"),
    dict(id="p41-ui-edit-visible", file="wp/ui/tab_pages.py",
         old='tl.editor_buttons(self, (REMOVE, EDIT) + self.EDITOR_ACTIONS, EDIT)', new='tl.editor_buttons(self, (REMOVE,), EDIT)', suites=UI2,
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
M4 = ("model/test_pkg41d.py",)
UI4 = ("ui/test_p41d.py",)
RC = "wp/app/rule_constants.py"
ENTRIES += [
    # ------------------------------------------------------------ P4 rule constants, pools, attacks (decision 1)
    dict(id="p41-rules-set", file=RC, old='    return session.dispatch("set_rule_setting", key=key, value=value)',
         new='    return session.dispatch("journal_note", text=str(value))', suites=M4 + UI4,
         rule="decision 1: a rule constant is set by set_rule_setting"),
    dict(id="p41-rules-reset", file=RC, old='    return session.dispatch("reset_rule_setting", key=key)',
         new='    return session.dispatch("journal_note", text=key)', suites=M4 + UI4,
         rule="decision 1: Reset gives the default back"),
    dict(id="p41-rules-search", file=RC, old="        if t and t not in v.key.casefold() and t not in str(label).casefold():",
         new="        if False:", suites=M4 + UI4, rule="decision 1: the constants list has a search"),
    dict(id="p41-rules-check", file=RC, old="    value = forms.parse(field(session, key), raw)",
         new="    value = raw", suites=M4 + UI4, rule="decision 2: a bad constant value is never saved"),
    dict(id="p41-ui-records-add", file="wp/ui/records_dialog.py",
         old='            return open_form(self.win, kind, oid, title=tr("tabs_page.edit_record"))\n        oid = self.selected()',
         new='            return None\n        oid = self.selected()', suites=UI4,
         rule="decision 1: a new pool / attack / maneuver opens its form"),
    dict(id="p41-ui-records-gate", file="wp/ui/records_dialog.py",
         old='    if not getattr(win.session, "editor_mode", False) or win.session.character is None:',
         new="    if win.session.character is None:", suites=UI4, rule="decision 2: editor mode only"),
]
M5 = ("model/test_pkg41e.py",)
UI5 = ("ui/test_p41e.py",)
PU = "wp/app/purchases.py"
ENTRIES += [
    # ------------------------------------------------------------ P5 the training purchase buttons (decision 1)
    dict(id="p41-buy-price", file=PU, old="    return ch.training - r.state.training, None", new="    return 0, None",
         suites=M5 + UI5, rule="decision 1: the price shown = what the purchase spends"),
    dict(id="p41-buy-refusal", file=PU, old="    except CommandError as e:\n        return price_of(ch, pid, p), e",
         new="    except CommandError as e:\n        return None, None", suites=M5 + UI5,
         rule="decision 1: a refused purchase is greyed with its reason"),
    dict(id="p41-buy-param", file=PU,
         old='    out = {p: value} if p else {}\n',
         new='    out = {}\n', suites=M5 + UI5,
         rule="decision 1: the chosen stat / skill / name goes to the purchase"),
    dict(id="p41-ui-buy-grey", file="wp/ui/action_table.py", old="                b.setEnabled(not row.why)",
         new="                b.setEnabled(True)", suites=UI5, rule="decision 1: Buy greyed when refused"),
]
