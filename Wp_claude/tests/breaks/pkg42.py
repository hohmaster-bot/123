"""Break registry: package 42 (P1 list / table fields of the form engine; P2 the skill form and the character name;
P3 the structured training purchases; P4 taking weapons / armor / spells; P5 the Spells tab and the field filters; later parts add their entries)."""
M1 = ("model/test_pkg42a.py",)
UI1 = ("ui/test_p42a.py",)
M2 = ("model/test_pkg42b.py",)
UI2 = ("ui/test_p42b.py",)
M3 = ("model/test_pkg42c.py",)
UI3 = ("ui/test_p42c.py",)
PF = "wp/app/purchase_forms.py"
M4 = ("model/test_pkg42d.py",)
UI4 = ("ui/test_p42d.py",)
CT = "wp/commands/catalog_take_cmds.py"
M5 = ("model/test_pkg42e.py",)
UI5 = ("ui/test_p42e.py",)
CX = "wp/catalog/catalog_index.py"
FT = "wp/app/form_tables.py"
FM = "wp/app/forms.py"

ENTRIES = [
    # ------------------------------------------------------------ P1 list / table fields
    dict(id="p42-table-cell", file=FT, old="            v = fm.parse(c, cell)\n", new="            v = cell\n",
         suites=M1 + UI1, rule="P1: every cell of a table row is checked like a field"),
    dict(id="p42-table-check", file=FT, old="        why = _check(tdef, rec)\n", new="        why = None\n",
         suites=M1, rule="P1: a trigger row must fit the trigger vocabulary (action / command)"),
    dict(id="p42-table-keepid", file=FT, old='        base = old.get(str(raw.get(ID, "") or "")) if idf else',
         new="        base = None if idf else", suites=M1, rule="P1: an edited row keeps its id and its other fields"),
    dict(id="p42-table-default", file=FT, old='                elif k in rec or (v != known[k] if k in known else v not in ("", 0, False)):',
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
         old="            elif isinstance(w, TableField):\n                out[key] = w.rows()\n",
         new="            elif isinstance(w, TableField):\n                out[key] = []\n", suites=UI1,
         rule="P1: the table widget gives its rows back to the form"),
    # ------------------------------------------------------------ P2 the skill form, the character name
    dict(id="p42-skill-form", file="wp/app/data/forms.json",
         old='  "skills": {"target": "entry", "fields": ["tier", "ranks", "stat", "armor_penalty_applies"]},',
         new='  "skills": {"target": "entry", "fields": ["tier", "stat", "armor_penalty_applies"]},', suites=M2 + UI2,
         rule="P2: the skill form edits the ranks by hand"),
    dict(id="p42-skill-tier", file="wp/app/form_enums.py", old='"skill_tiers": skills.TIERS,', new='"skill_tiers": skills.TIERS + ("legendary",),',
         suites=M2, rule="P2: the tier of a skill is one of the core tiers"),
    dict(id="p42-ui-skill-edit", file="wp/ui/tab_pages2.py",
         old="    EDITABLE = True                    # package 42 P2", new="    EDITABLE = False                   # package 42 P2",
         suites=UI2, rule="P2: the Skills tab has Edit in the editor mode"),
    dict(id="p42-name-cmd", file="wp/commands/sheet_cmds.py", old="    return commit(replace(ch, name=name), \"set_character_name\"",
         new="    return commit(ch, \"set_character_name\"", suites=M2 + UI2,
         rule="decision 3: set_character_name stores the name (journal, undo)"),
    dict(id="p42-name-empty", file="wp/commands/sheet_cmds.py", old="    if not name:\n        raise CommandError(\"a character needs a name\"",
         new="    if False:\n        raise CommandError(\"a character needs a name\"", suites=M2,
         rule="decision 3: an empty character name is refused"),
    dict(id="p42-name-fallback", file=FM, old="    return (ch.name if ch is not None else \"\") or session.name",
         new="    return ch.name if ch is not None else \"\"", suites=M2,
         rule="decision 3: an old file without a name shows its file name"),
    dict(id="p42-name-view", file="wp/app/views.py",
         old='"name": (ch.name or (session.name if session is not None else "")),',
         new='"name": session.name if session is not None else "",', suites=M2,
         rule="decision 3: the sheet view gives the character name"),
    dict(id="p42-ui-title", file="wp/ui/window.py", old="        if ALL in topics:\n            self.update_title()\n", new="",
         suites=UI2, rule="decision 3: the window title follows the character name"),
    # ------------------------------------------------------------ P3 structured training purchases (Q320)
    dict(id="p42-buy-parse", file=PF, old="    values = forms.parse_all(fields(session, pid), raws)\n",
         new="    values = dict(raws)\n", suites=M3,
         rule="P3: the inputs of a purchase are checked like form fields (a whole number, its limits)"),
    dict(id="p42-buy-dryrun", file=PF, old="        r = dispatch(ch, cmd, **params)\n    except CommandError as e:\n        return None, e\n",
         new="        r = dispatch(ch, cmd, **params)\n    except CommandError as e:\n        return (), None\n",
         suites=M3 + UI3, rule="P3: the dry run of the command refuses (no points, no attention)"),
    dict(id="p42-buy-deltas", file=PF, old="    return tuple((f, getattr(r.state, f) - getattr(ch, f)) for f in DELTA_FIELDS",
         new="    return tuple((f, 0) for f in DELTA_FIELDS", suites=M3 + UI3,
         rule="P3: the dry run shows what is paid and gained"),
    dict(id="p42-buy-first", file=PF, old="            default = ch[0]                      # a choice starts",
         new="            default = \"\"                      # a choice starts", suites=M3,
         rule="P3: a choice field starts at its first value"),
    dict(id="p42-buy-form", file=FM, old="        return purchase_forms.plan(session, form[len(PURCHASE):], raws)\n",
         new="        return []\n", suites=M3 + UI3, rule="P3: Buy runs the purchase command (journal, undo)"),
    dict(id="p42-ui-buy-grey", file="wp/ui/purchase_dialog.py", old="            b.setEnabled(refusal is None or needs_input)",
         new="            b.setEnabled(True)", suites=UI3, rule="P3: a button refused by its dry run is greyed"),
    dict(id="p42-ui-buy-dialog", file="wp/ui/purchase_dialog.py", old="        self.save_button.setEnabled(refusal is None)\n",
         new="        self.save_button.setEnabled(True)\n", suites=UI3,
         rule="P3: the dialog greys Buy with the refusal of the current inputs"),
    # ------------------------------------------------------------ P4 weapons / armor / shields / spells (Q304)
    dict(id="p42-take-weapon", file=CT,
         old='        new = _weapon(ch, entry, levels) if kind == "weapons" else _built(ch, kind, entry)\n',
         new='        new = ch if kind == "weapons" else _built(ch, kind, entry)\n', suites=M4 + UI4, rule="P4: a weapon is taken as an inventory item"),
    dict(id="p42-take-armor", file=CT,
         old='        new = _weapon(ch, entry, levels) if kind == "weapons" else _built(ch, kind, entry)\n',
         new='        new = ch if kind == "armor_shields" else _built(ch, kind, entry)\n', suites=M4 + UI4, rule="P4: armor / a shield is taken as an inventory item"),
    dict(id="p42-take-spell", file=CT, old='    if kind == "spells":\n        return _spell(ch, entry, cost)\n', new="",
         suites=M4 + UI4, rule="P4: a spell is taken into the spell list"),
    dict(id="p42-take-spell-twice", file=CT, old="    if any(s.source == CATALOG + entry[\"id\"] for s in ch.spells):",
         new="    if False:", suites=M4, rule="P4: a spell taken from the same entry twice is refused"),
    dict(id="p42-take-spell-price", file=CT, old="        return new_spell_price(ch, _circle(entry))",
         new="        return 1", suites=M4 + UI4, rule="P4: Buy of a spell pays the new spell price"),
    dict(id="p42-take-source", file='wp/catalog/convert.py',
         old='return replace(wcat.make_item(cat, entry["id"], iid), source="catalog:" + entry["id"])',
         new='return replace(wcat.make_item(cat, entry["id"], iid), source="")', suites=M4 + UI4,
         rule="P4: a taken weapon records its source catalog:<id>"),
    # ------------------------------------------------------------ P5 the Spells tab, the catalog field filters
    dict(id="p42-filter-match", file=CX,   # package 46: the match goes through catalog_filters.keeps
         old="                 and all(cf.keeps(r.entry, by.get(f, {\"field\": f, \"type\": cf.CHOICE}), c) for f, c in want.items()))",
         new="                 and True)", suites=M5 + UI5, rule="P5: a field filter keeps the rows with the value"),
    dict(id="p42-filter-list", file="wp/catalog/catalog_filters.py",   # package 46: moved there
         old="    return tuple(str(x) for x in v) if isinstance(v, (list, tuple)) else (str(v),)",
         new="    return (str(v),)", suites=M5, rule="P5: a list field (classes) matches each of its values"),
    dict(id="p42-filter-data", file="wp/catalog/data/catalog_filters.json",   # package 46: the tab filters file
         old='"spells": [{"field": "circle", "type": "choice"}, {"field": "classes", "type": "choice"}]',
         new='"spells": [{"field": "circle", "type": "choice"}]',
         suites=M5 + UI5, rule="P5: the filter fields are data (spells: circle and class)"),
    dict(id="p42-spell-rows", file="wp/ui/tab_logic.py", old='        out.append(("", c, "", (), (), ""))\n', new="",
         suites=M5 + UI5, rule="P5: the spells are grouped by circle (a title row per circle)"),
    dict(id="p42-spell-remove", file="wp/commands/remove_cmds.py",
         old='         "spells": "spid",             # package 42 P5', new='                                       # package 42 P5',
         suites=M5 + UI5, rule="P5: a taken spell is removed in the editor mode"),
    dict(id="p42-ui-spells-tab", file="wp/ui/work_tabs.py",
         old="\"spells\": (\"wp.ui.tab_spells\", \"SpellsPage\"),",
         new="",
         suites=UI5, rule="P5: the Spells tab has content"),
]
