"""Break registry: package 39 (P1 small fixes; later parts add their entries below)."""
M1 = ("model/test_pkg39a.py",)
UI1 = ("ui/test_p39a.py",)
RAN = "wp/catalog/data/races/ranniag.json"

ENTRIES = [
    # ------------------------------------------------------------ P1 Banner of Blood (decision 7), notes menu (6)
    dict(id="p39-banner-minus", file=RAN,
         old='"note": "-"\n      },\n      {\n       "target": "const:comfort.fight_minus",\n       "value": 1',
         new='"note": "-"\n      },\n      {\n       "target": "const:comfort.fight_minus",\n       "value": 0',
         suites=M1, rule="decision 7: Banner of Blood comfort per fight 1 less"),
    dict(id="p39-banner-max", file=RAN,
         old='"value": -1\n      }\n     ],\n     "auto": false\n    },\n    {\n     "id": "banner_of_blood_buyout"',
         new='"value": 0\n      }\n     ],\n     "auto": false\n    },\n    {\n     "id": "banner_of_blood_buyout"',
         suites=M1, rule="decision 7: Banner of Blood comfort per fight at most 3"),
    dict(id="p39-banner-buyout", file=RAN,
         old='"Buy-out: Banner of Blood",\n     "text": "The drawback is bought out.",\n     "effects": [',
         new='"Buy-out: Banner of Blood",\n     "text": "The drawback is bought out.",\n     "effects_x": [',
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
