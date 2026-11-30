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
         old='"value": -1\n    }\n   ],\n   "auto": false\n  },\n  {\n   "id": "banner_of_blood_buyout"',
         new='"value": 0\n    }\n   ],\n   "auto": false\n  },\n  {\n   "id": "banner_of_blood_buyout"',
         suites=M1, rule="decision 7: Banner of Blood comfort per fight at most 3"),
    dict(id="p39-banner-buyout", file=RAN_AB,
         old='"Buy-out: Banner of Blood",\n   "text": "The drawback is bought out.",\n   "effects": [',
         new='"Buy-out: Banner of Blood",\n   "text": "The drawback is bought out.",\n   "effects_x": [',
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
         old='                sources.update((e["id"], part.label_id()) for e in part.entries)',
         new='                sources.update(())', suites=M2,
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
    dict(id="p39-data-label", file="wp/catalog/data/races/ranniag.json",
         old='"source": {\n  "id": "ranniag"', new='"source": {\n  "id": "core"', suites=M2,
         rule="decision 2: the shipped file ranniag carries the label ranniag"),
    dict(id="p39-create-label", file="wp/catalog/catalog_cmds.py", old="    name = source or title",
         new='    name = ""', suites=M2, rule="decision 2: a user-made file gets its label when it is created"),
    dict(id="p39-save-label", file=ST, old='        out["source"] = _plain(cat.source)', new="        pass",
         suites=M2, rule="decision 2: a user file keeps its label on save"),
    dict(id="p39-ui-filter", file="wp/ui/tab_pages2.py",
         old='ix = ui_data.catalog_index(s, self.source.currentData() or ui_data.ALL,',
         new='ix = ui_data.catalog_index(s, ui_data.ALL,', suites=UI2,
         rule="decision 3: the window passes the chosen source"),
]
M3 = ("model/test_pkg39c.py",)
TK = "wp/commands/catalog_take_cmds.py"
RC = "wp/catalog/race_catalog.py"
ENTRIES += [
    # ------------------------------------------------------------ P3 race abilities as entries, Buy / Add (4, 5)
    dict(id="p39-resolve-ref", file=RC, old="            if a in abilities:", new="            if False:",
         suites=M3, rule="decision 4: a race lists its abilities by reference"),
    dict(id="p39-resolve-id", file=RC, old='    aid = d.pop("ability_id", None) or d["id"]',
         new='    aid = d["id"]', suites=M3, rule="decision 4: a shared ability keeps the id the character gets"),
    dict(id="p39-take-source", file=TK, old="    feat = replace(races.ability_feat(rid, a), cost=cost)",
         new='    feat = replace(races.ability_feat("x", a), cost=cost)', suites=M3,
         rule="decision 5: a taken race ability has the source race:<its race>"),
    dict(id="p39-take-grants", file=TK,
         old="    return replace(ch, feats=ch.feats + (feat,) + _granted(ch, a, grants, rid))",
         new="    return replace(ch, feats=ch.feats + (feat,))", suites=M3,
         rule="decision 5: a race ability brings the feats it grants"),
    dict(id="p39-buy-pay", file=TK, old="    return commit(replace(new, training=left), \"catalog_buy\",",
         new="    return commit(replace(new, training=ch.training), \"catalog_buy\",", suites=M3 + UI2,
         rule="decision 5: Buy pays the price in training"),
    dict(id="p39-buy-price", file=TK, old="    if cost is None:\n        raise CommandError(",
         new="    if False:\n        raise CommandError(", suites=M3 + UI2,
         rule="decision 5: Buy is refused without a price"),
    dict(id="p39-buy-needs", file=TK, old="    if check and need and not any(f.fid == need for f in ch.feats):",
         new="    if False:", suites=M3, rule="decision 5: Buy checks the conditions (needs)"),
    dict(id="p39-add-free", file=TK,
         old="    new = taken(ch, kind, e, grants, sub)\n    return commit(new, \"catalog_add\"",
         new="    new = taken(ch, kind, e, grants, sub, check=True)\n    new = replace(new, training=new.training - 1)\n"
             "    return commit(new, \"catalog_add\"", suites=M3, rule="decision 5: Add is free, no conditions"),
    dict(id="p39-add-journal", file=TK, old='{"kind": kind, "id": e["id"], "added": FREE})',
         new='{"kind": kind, "id": e["id"]})', suites=M3, rule="decision 5: the journal says added free"),
    dict(id="p39-train-lock", file=TK, old="        if not ok:\n            raise CommandError(\"the training",
         new="        if False:\n            raise CommandError(\"the training", suites=M3,
         rule="decision 5: Buy of a training checks its unlock"),
    dict(id="p39-feat-source", file=TK, old="source=CATALOG + t.fid, cost=cost,", new='source="x", cost=cost,',
         suites=M3, rule="decision 5: the source of a taken feat is catalog:<id>"),
    dict(id="p39-item-add", file=TK, old="    return replace(ch, items=ch.items + (item,))",
         new="    return ch", suites=M3, rule="decision 5: Add an item puts it in the inventory"),
    dict(id="p39-take-kinds", file="wp/catalog/data/catalog_schemas.json",
         old='  "items": {}, "statuses": {}, "skills": {}, "races": {}',
         new='  "statuses": {}, "skills": {}, "races": {}', suites=M3, rule="decision 5: items can be taken"),
    dict(id="p39-ui-race-resolve", file="wp/app/ui_data.py",
         old="                return rcat.resolve(e, rcat.by_id(session.catalog(rcat.KIND)))",
         new="                return json.loads(json.dumps(e))", suites=("ui/test_race36.py", "model/test_pkg39c.py"),
         rule="decision 4: the Race tab gives take_race the race with its abilities resolved"),
    dict(id="p39-ui-offer", file="wp/app/ui_data.py", old="            out[key] = None\n",
         new="            out[key] = CommandError(\"x\", \"no_price\")\n", suites=M3 + UI2,
         rule="decision 5: Buy / Add are greyed only when refused"),
    dict(id="p39-ui-take", file="wp/ui/tab_pages2.py",
         old='            return None if p is None else self.run("catalog_" + key, **p)',
         new='            return None if p is None else self.run("catalog_add", **p)', suites=UI2,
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
         old="    record = next((r for r in ch.attacks + rec.visible(ch) if r.rid == rid), None)",
         new="    record = next((r for r in ch.attacks if r.rid == rid), None)", suites=("app/test_audit39.py",),
         rule="audit: the default unarmed attack can be used"),
]
