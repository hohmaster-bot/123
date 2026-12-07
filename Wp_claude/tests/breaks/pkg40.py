"""Break registry: package 40 (P1 comfort row; later parts add their entries below)."""
UI1 = ("ui/test_p40a.py",)
RES = "wp/ui/data/resources.json"

ENTRIES = [
    # ------------------------------------------------------------ P1 comfort in the resources block (decision 7)
    dict(id="p40-comfort-row", file=RES,
         old='"order": ["hp", "balance", "spirit", "mana", "comfort"]',
         new='"order": ["hp", "balance", "spirit", "mana"]', suites=UI1,
         rule="decision 7: the comfort row in the resources block of the default profile"),
    dict(id="p40-comfort-buttons", file=RES,
         old='"comfort": ["minus", "plus"], "pool"', new='"pool"', suites=UI1,
         rule="decision 7: comfort -1 / +1 like the other resources"),
]
M2 = ("model/test_pkg40b.py",)
RAN_AB = "wp/catalog/data/race_abilities/ranniag.json"
RACES_PY = "wp/model/races.py"
ENTRIES += [
    # ------------------------------------------------------------ P2 abilities-only data (decisions 1, 2)
    dict(id="p40-ability-statuses", file=RACES_PY,
         old="        new = tuple(r for r in (make(rid, d, source) for d in a.get(coll, ())) if getattr(r, key) not in have)",
         new="        new = ()", suites=M2, rule="decision 2: an ability taken alone brings its statuses / pools / quirks"),
    dict(id="p40-ability-speed", file=RACES_PY,
         old='        fields["base_speed"] = int(a["speed"])', new="        pass", suites=M2,
         rule="decision 1: a base ability '<race>: speed' alone gives the speed"),
    dict(id="p40-ability-brought", file=RACES_PY,
         old="    feat = replace(feat, brought=tuple(brought))", new="    feat = replace(feat, brought=())", suites=M2,
         rule="decision 2: the ability records what it brought (removing it takes exactly that away)"),
    dict(id="p40-data-dance-charge", file=RAN_AB,
         old='"source_ref": "feat:dance_with_blades_moon"', new='"source_ref": ""', suites=M2,
         rule="decision 2: Dance with blades alone: its status charge is refilled at the combat start"),
    dict(id="p40-data-mordon-speed", file=RAN_AB,
         old='"name_en": "Mordon: speed",\n   "module": "ranniag",\n   "speed": 25',
         new='"name_en": "Mordon: speed",\n   "module": "ranniag",\n   "speed": 30', suites=M2,
         rule="decision 1: the Mordon speed part keeps the race speed 25"),
]
M3 = ("model/test_pkg40c.py",)
UI3 = ("ui/test_p40b.py",)
PK = "wp/commands/pack_cmds.py"
ENTRIES += [
    # ------------------------------------------------------------ P3 ready packs, the race name (decisions 3, 4)
    dict(id="p40-pack-name", file=PK, old="        ch = replace(ch, race_name=str(pack.get(\"name\") or pack[\"id\"]))",
         new="        pass", suites=M3 + UI3, rule="decision 3: taking a race pack sets the race name"),
    dict(id="p40-pack-pay", file=PK, old="        left = tr.pay(ch.training, cost, tr.TRAINING)",
         new="        left = ch.training", suites=M3, rule="decision 3: Buy pays the sum of the priced entries"),
    dict(id="p40-pack-sum", file=PK, old="        cost += c\n", new="        cost = c\n", suites=M3,
         rule="decision 3: the price of a pack is the SUM of its priced entries"),
    dict(id="p40-pack-check", file=PK, old="        c = _cost(ch, kind, e) if check else 0\n        try:\n"
                                           "            ch = tk.taken(ch, kind, e, grants, cost=c, check=check)",
         new="        c = _cost(ch, kind, e) if check else 0\n        try:\n"
             "            ch = tk.taken(ch, kind, e, grants, cost=c, check=False)", suites=M3,
         rule="decision 3: Buy checks the conditions of each entry"),
    dict(id="p40-pack-skip", file=PK, old='SKIPPED = ("feat_already_sheet", "skill_already_sheet", "class_already_taken")',
         new="SKIPPED = ()", suites=M3, rule="an entry already held is skipped"),
    dict(id="p40-race-name", file="wp/commands/race_cmds.py",
         old="    return commit(replace(ch, race_name=name), \"set_race_name\",",
         new="    return commit(ch, \"set_race_name\",", suites=M3, rule="decision 4: the race is a free name"),
    dict(id="p40-race-old-name", file="wp/model/races.py",
         old='    return ch.race_name or snapshot(ch).get("name") or ch.race_id', new="    return ch.race_name",
         suites=M3, rule="decision 4: a character saved before shows its race as its race name"),
    dict(id="p40-unlock-race", file="wp/model/trainings.py",
         old='        ok = ch.race_id == oid or any(f.source == "race:" + oid for f in ch.feats)',
         new="        ok = ch.race_id == oid", suites=M3, rule="a race unlock is met by an ability of that race"),
    dict(id="p40-data-pack", file="wp/catalog/data/packs/ranniag.json",
         old='"race_abilities:mordon_stats",', new="", suites=M3,
         rule="decision 3: every race is a pack of its abilities (Mordon 11)"),
    dict(id="p40-ui-packs", file="wp/ui/tab_catalogs.py", old="        if self.packs_tab():\n            self._packs(tr, s)",
         new="        if False:\n            self._packs(tr, s)", suites=UI3, rule="decision 3: the catalog tab Ready packs"),
    dict(id="p40-ui-pack-cmd", file="wp/app/ui_data.py",
         old='    return ("pack_" if kind == PACKS else "catalog_") + key', new='    return "catalog_" + key',
         suites=UI3, rule="decision 3: Add / Buy of a pack run pack_add / pack_buy"),
]
M4 = ("model/test_pkg40d.py",)
UI4 = ("ui/test_p40c.py",)
RM = "wp/commands/remove_cmds.py"
ENTRIES += [
    # ------------------------------------------------------------ P4 remove in the editor mode (decision 5)
    dict(id="p40-remove-brought", file=RM, old="        elif coll in BROUGHT:\n            ch = _remove(ch, coll, x, removed)",
         new="        elif coll in BROUGHT:\n            pass", suites=M4 + UI4,
         rule="decision 5: removing an ability removes everything it brought"),
    dict(id="p40-remove-speed", file=RM, old="            ch = replace(ch, base_speed=int(x))", new="            pass",
         suites=M4, rule="Q308: removing a speed ability gives the replaced speed back"),
    dict(id="p40-remove-attacks", file=RM, old="    if collection == \"items\":          # the item's attack",
         new="    if False:          # the item's attack", suites=("model/test_pkg40d.py", "app/test_fuzz.py"),
         rule="decision 5: an item's attack records go with it"),
    dict(id="p40-remove-editor", file="wp/app/session.py",
         old="        if command in source_cmds.EDITOR_ONLY + remove_cmds.EDITOR_ONLY and not self.editor_mode:",
         new="        if command in source_cmds.EDITOR_ONLY and not self.editor_mode:", suites=M4,
         rule="decision 5: Remove only in the editor mode"),
    dict(id="p40-ui-remove-visible", file="wp/ui/tab_pages.py",
         old='                self.buttons[k].setVisible(bool(getattr(self.session, "editor_mode", False)))',
         new="                self.buttons[k].setVisible(True)", suites=UI4,   # package 41: the loop of P2
         rule="decision 5: the Remove button is not visible outside the editor mode"),
    dict(id="p40-ui-remove-status", file="wp/ui/status_blocks.py",
         old='                if getattr(self.session, "editor_mode", False):   # package 40 P4',
         new="                if False:   # package 40 P4", suites=UI4, rule="decision 5: statuses have Remove too"),
    dict(id="p40-ui-remove-race", file="wp/ui/tab_race.py",
         old="    REMOVABLE = True\n", new="    REMOVABLE = False\n", suites=UI4,
         rule="decision 5: the Race tab has Remove"),
]
M5 = ("model/test_pkg40e.py",)
ST = "wp/catalog/store.py"
ENTRIES += [
    # ------------------------------------------------------------ P5 player catalog files (decision 6)
    dict(id="p40-files-load", file=ST, old="    extras = tuple(_labelled(load(x)) for x in extra_paths(folder, kind))",
         new="    extras = ()", suites=M5 + UI3, rule="decision 6: every user file of a kind is loaded"),
    dict(id="p40-files-label", file=ST, old="            sources[e[\"id\"]] = part.label_id()",
         new="            sources[e[\"id\"]] = main.label_id()", suites=M5,
         rule="decision 6: each user file keeps its own label"),
    dict(id="p40-files-keep", file=ST, old="                                                      if cat.entry_files.get(e[\"id\"]) == part.path]))))",
         new="                                                      if False]))))", suites=M5,
         rule="decision 6: an edited entry keeps its file"),
    dict(id="p40-files-index", file="wp/catalog/catalog_index.py",
         old="    return layers.user.label_id(eid)       # package 40 P5", new="    return layers.user.label_id()       # package 40 P5",
         suites=M5, rule="decision 6: the source filter counts the entries per label"),
    dict(id="p40-files-new", file="wp/app/session.py",
         old="        path = os.path.join(folder, kind + cstore.EXTRA + name + \".json\")",
         new="        path = os.path.join(folder, kind + \".json\")", suites=M5 + UI3,
         rule="decision 6: creating a new file (asked label) makes its own file"),
]
