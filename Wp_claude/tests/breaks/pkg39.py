"""Break registry: package 39 (P1 small fixes; later parts add their entries below)."""
M1 = ("model/test_pkg39a.py",)
UI1 = ("ui/test_p39a.py",)
RAN = "wp/catalog/data/races/ranniag.json"
RAN_AB = "wp/catalog/data/race_abilities/ranniag.json"   # package 39 P3: the abilities moved here

ENTRIES = [
    # ------------------------------------------------------------ P1 Banner of Blood (decision 7), notes menu (6)
    dict(id="p39-banner-minus", file=RAN_AB,
         old='"note": "-"\n    },\n    {\n     "target": "const:comfort.fight_minus",\n     "value": 1',
         new='"note": "-"\n    },\n    {\n     "target": "const:comfort.fight_minus",\n     "value": 0',
         suites=M1, rule="decision 7: Banner of Blood comfort per fight 1 less"),
    dict(id="p39-banner-max", file=RAN_AB,
         old='"value": -1\n    }\n   ],\n   "auto": false,\n   "module": "ranniag"\n  },\n  {\n   "id": "banner_of_blood_buyout"',
         new='"value": 0\n    }\n   ],\n   "auto": false,\n   "module": "ranniag"\n  },\n  {\n   "id": "banner_of_blood_buyout"',
         suites=M1, rule="decision 7: Banner of Blood comfort per fight at most 3"),
    dict(id="p39-banner-buyout", file=RAN_AB,
         old='"text_en": "The drawback is bought out.",\n   "effects": [\n    {\n     "target": "const:comfort.fight_minus",',
         new='"text_en": "The drawback is bought out.",\n   "effects_x": [\n    {\n     "target": "const:comfort.fight_minus",',
         suites=M1, rule="decision 7: the Banner buy-out gives the normal comfort per fight"),
    dict(id="p39-notes-menu", file="wp/ui/menus.py",
         old='    _act(win, v, "notes", lambda: __import__("wp.ui.notes_dialog", fromlist=["x"]).open_notes(win))',
         new='    _act(win, v, "notes", lambda: None)', suites=UI1,
         rule="decision 6: View > notes opens the notes part without the editor mode"),
]
M2 = ("model/test_pkg39b.py",)
UI2 = ("ui/test_p39b.py",)
IX = "wp/catalog/catalog_index.py"
ST = "wp/catalog/store.py"
ENTRIES += [
    # ------------------------------------------------------------ P2 catalog sources and filters (decisions 2, 3)
    dict(id="p39-label-inherit", file=IX,
         old="    if layer in (cs.SHIPPED, cs.OVERRIDE) and layers.shipped is not None:",
         new="    if False:", suites=M2, rule="decision 2: an entry inherits the label of its shipped file"),
    dict(id="p39-label-folder", file=ST,
         old='        sources.update((e["id"], part.label_id()) for e in part.entries)',
         new='        sources.update(())', suites=M2,
         rule="decision 2: every module file of a folder kind keeps its own label"),
    dict(id="p39-labels-user", file=IX,
         old="    for lb in shipped + user:", new="    for lb in shipped:", suites=M2,
         rule="decision 3: the labels of the user files are listed too"),
    dict(id="p39-labels-implicit", file=IX,
         old="    return bool(cat.entries) or bool(cat.path and os.path.exists(cat.path))",
         new="    return True", suites=M2, rule="decision 3: only labels found in loaded files"),
    dict(id="p39-warn", file=IX,
         old='                 if r.entry.get("module") and str(r.entry["module"]) != r.source)',
         new='                 if False)', suites=M2, rule="decision 2: a module / label conflict is a warning"),
    dict(id="p39-filter-source", file=IX,
         old='(source == ALL or r.source == source)', new='(True or r.source == source)', suites=M2 + UI2,
         rule="decision 3: the source filter"),
    dict(id="p39-filter-kind", file=IX,
         old='(kind == ALL or r.kind == kind)', new='(True or r.kind == kind)', suites=M2 + UI2,
         rule="decision 3: the type filter works together with the source filter"),
    dict(id="p39-data-label", file="wp/catalog/data/packs/ranniag.json",   # package 40: races -> packs
         old='"source": {\n  "id": "ranniag"', new='"source": {\n  "id": "core"', suites=M2,
         rule="decision 2: the shipped file ranniag carries the label ranniag"),
    dict(id="p39-create-label", file="wp/catalog/catalog_cmds.py", old="    name = source or title",
         new='    name = ""', suites=M2, rule="decision 2: a user-made file gets its label when it is created"),
    dict(id="p39-save-label", file=ST, old='        out["source"] = _plain(cat.source)', new="        pass",
         suites=M2, rule="decision 2: a user file keeps its label on save"),
    dict(id="p39-ui-filter", file="wp/ui/tab_catalogs.py",   # package 40: the page moved
         old='source, text = self.source.currentData() or ui_data.ALL, self.search.text()',   # package 46
         new='source, text = ui_data.ALL, self.search.text()', suites=UI2,
         rule="decision 3: the window passes the chosen source"),
]
M3 = ("model/test_pkg39c.py",)
TK = "wp/commands/catalog_take_cmds.py"
RC = "wp/catalog/race_catalog.py"
ENTRIES += [
    # ------------------------------------------------------------ P3 race abilities as entries, Buy / Add (4, 5)
    dict(id="p39-resolve-id", file=RC, old='    aid = d.pop("ability_id", None) or d["id"]',
         new='    aid = d["id"]', suites=M3, rule="decision 4: a shared ability keeps the id the character gets"),
    dict(id="p39-take-source", file=TK, old="    new = races.take_ability(ch, rid, a, cost)     # package 40: with its statuses, pools, quirks, languages, speed",
         new='    new = races.take_ability(ch, "x", a, cost)', suites=M3,
         rule="decision 5: a taken race ability has the source race:<its race>"),
    dict(id="p39-take-grants", file='wp/commands/race_cmds.py',
         old='feats=new.feats[:-1] + (feat,) + granted)',
         new='feats=new.feats[:-1] + (feat,))', suites=M3,
         rule="decision 5: a race ability brings the feats it grants"),
    dict(id="p39-buy-pay", file=TK, old="    return commit(replace(new, training=left), \"catalog_buy\",",
         new="    return commit(replace(new, training=ch.training), \"catalog_buy\",", suites=M3 + UI2,
         rule="decision 5: Buy pays the price in training"),
    dict(id="p39-buy-price", file=TK, old='    if cost is None:\n        if not is_gift():\n            raise CommandError("%s has no price in training"',
         new='    if cost is None:\n        if False:\n            raise CommandError("%s has no price in training"', suites=M3 + UI2,
         rule="decision 5: Buy is refused without a price"),
    dict(id="p39-buy-needs", file=TK, old="    if check and need and not any(f.fid == need for f in ch.feats):",
         new="    if False:", suites=M3, rule="decision 5: Buy checks the conditions (needs)"),
    dict(id="p39-add-free", file=TK,
         old="    new = taken(ch, kind, e, grants, sub, levels=levels, parents=parents, statuses=statuses)\n    new = branded(ch, new, organisation)\n",
         new="    new = taken(ch, kind, e, grants, sub, check=True, levels=levels, parents=parents, statuses=statuses)\n    new = replace(branded(ch, new, organisation), training=new.training - 1)\n", suites=M3, rule="decision 5: Add is free, no conditions"),
    dict(id="p39-add-journal", file=TK, old='{"kind": kind, "id": e["id"], "added": FREE}, **_warned',
         new='{"kind": kind, "id": e["id"]}, **_warned', suites=M3, rule="decision 5: the journal says added free"),
    dict(id="p39-train-lock", file=TK, old='        if not ok:\n            condition("the training',
         new='        if False:\n            condition("the training', suites=M3,
         rule="decision 5: Buy of a training checks its unlock"),
    dict(id="p39-feat-source", file="wp/commands/feat_take.py", old="title=t.name, flags=t.flags, source=source, cost=cost,", new='title=t.name, flags=t.flags, source="x", cost=cost,',
         suites=M3, rule="decision 5: the source of a taken feat is catalog:<id>"),
    dict(id="p39-item-add", file=TK, old="    return replace(ch, items=ch.items + (cc.laid(item),))",
         new="    return ch", suites=M3, rule="decision 5: Add an item puts it in the inventory"),
    dict(id="p39-take-kinds", file="wp/catalog/data/catalog_schemas.json",
         old='  "items": {"money": "price_sp"}, "statuses": {}, "skills": {}, "packs": {}',
         new='  "statuses": {}, "skills": {}, "packs": {}', suites=M3, rule="decision 5: items can be taken"),
    dict(id="p39-ui-offer", file="wp/app/ui_data.py", old="            out[key] = None\n",
         new="            out[key] = CommandError(\"x\", \"no_price\")\n", suites=M3 + UI2,
         rule="decision 5: Buy / Add are greyed only when refused"),
    dict(id="p39-ui-take", file="wp/ui/tab_catalogs.py",   # package 40: the page moved
         old='            cmd = ui_data.take_command(row.kind, key)\n',   # package 47: the command named first
         new='            cmd = "catalog_add"\n', suites=UI2,
         rule="decision 5: the Buy button runs catalog_buy"),
]
ENTRIES += [
    # ------------------------------------------------------------ P4 the audit fix
    dict(id="p39-audit-comfort-text", file="wp/i18n/en.json", old='"reason.not_enough_comfort": ',
         new='"reason.not_enough_comfort_x": ', suites=("app/test_audit39.py",),
         rule="audit: a drive level refusal has its text"),
]
ENTRIES += [
    dict(id="p39-audit-unarmed", file="wp/commands/attack_cmds.py",
         old="    record = next((r for r in rec.records(ch) + rec.visible(ch) if r.rid == rid), None)",
         new="    record = next((r for r in rec.records(ch) if r.rid == rid), None)", suites=("app/test_audit39.py",),
         rule="audit: the default unarmed attack can be used"),
]
