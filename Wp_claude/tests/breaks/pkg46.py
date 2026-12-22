"""Break registry: package 46 (P1 the class options cut into abilities + packs, owner Q342 / Q337 / Q339; P2 the
catalog search; P3 the type tabs with their own filters; P4 the module field)."""
M1 = ("model/test_pkg46a.py",)
CV = "wp/model/class_view.py"
AB = "wp/catalog/data/class_abilities/core.json"
PK = "wp/catalog/data/packs/core.json"

ENTRIES = [
    # ------------------------------------------------------------ P1 Q342: an option counts once in its group
    dict(id="p46-option-count", file=CV, old="            taken.add(f.option or f.fid)\n",
         new="            taken.add(f.fid)\n", suites=M1,
         rule="Q342: an option counts as taken when any of its abilities is taken (once)"),
    dict(id="p46-option-feat", file="wp/model/races.py", old='option=str(a.get("option", "")), choice_kind',
         new='option="", choice_kind', suites=M1, rule="Q342: a cut ability carries its option"),
    dict(id="p46-option-pack-warn", file="wp/commands/pack_cmds.py",
         old='if pack.get("pack_kind") in (CLASS_LEVEL, CLASS_OPTION) else {}',
         new='if pack.get("pack_kind") == CLASS_LEVEL else {}', suites=M1,
         rule="Q342: a class option pack result lists the class warnings"),
    dict(id="p46-tauma-pack", file=PK,
         old='    "class_abilities:koldun_tauma_shield",\n    "class_abilities:koldun_tauma_barrier"\n',
         new='    "class_abilities:koldun_tauma_shield"\n', suites=M1,
         rule="Q342: the pack 'Taumaturgija' = Shchit + Bar'er"),
    dict(id="p46-tower-number", file=AB, old='     "formula": "2 * professionalism * min(1, max(0, professionalism - 1))"',
         new='     "formula": "2 * professionalism"', suites=M1 + ("model/test_pkg49a.py",),
         rule="package 47 owner: the tower slots 1 -> 0, 2 -> 4, 3 -> 6"),
    dict(id="p46-no-skill-points", file=CV, old='{"id": ci.cid, "name": ci.name, "hit_die": ci.hit_die,\n',
         new='{"id": ci.cid, "name": ci.name, "hit_die": ci.hit_die, "skill_points": "",\n', suites=M1 + (
             "model/test_pkg45c.py",), rule="Q337: no skill points in the class view"),
]
M2 = ("model/test_pkg46b.py",)
UI = ("ui/test_p46.py",)
CI = "wp/catalog/catalog_index.py"
CF = "wp/catalog/catalog_filters.py"
TC = "wp/ui/tab_catalogs.py"
ENTRIES += [
    # ------------------------------------------------------------ P2 the search by name
    dict(id="p46-search-en", file=CI, old='    return (r.id, r.name, str(e.get("name_en") or "")) + tuple(',
         new='    return (r.id, r.name) + tuple(', suites=M2, rule="P2: the search finds the English name too"),
    dict(id="p46-search-case", file=CI, old='    t = (text or "").strip().casefold()\n',
         new='    t = (text or "").strip()\n', suites=M2, rule="P2: the search is case-insensitive"),
    dict(id="p46-search-together", file=CI,
         old='            "rows": filtered(base, fields=fields, decl=decl) if fields else base,',
         new='            "rows": filtered(every, source, kind, fields=fields, decl=decl) if fields else base,',
         suites=M2, rule="P2: the search works together with every other filter"),
    dict(id="p46-ui-search", file=TC,
         old="        return ui_data.catalog_index(s, source, kind, text=text, fields=self.field_choice())",
         new="        return ui_data.catalog_index(s, source, kind, fields=self.field_choice())", suites=UI,
         rule="P2: the search box filters both tabs"),
    # ------------------------------------------------------------ P3 the type tabs and their filters (data)
    dict(id="p46-decl-range", file="wp/catalog/data/catalog_filters.json",
         old='{"field": "level", "type": "range", "fields": ["level", "min_level"]}',
         new='{"field": "level", "type": "choice"}', suites=M2 + UI,
         rule="P3: class abilities filter a level range from - to"),
    dict(id="p46-decl-race", file="wp/catalog/data/catalog_filters.json",
         old='"race_abilities": [{"field": "race", "type": "choice"}, ',
         new='"race_abilities": [', suites=M2 + UI, rule="P3: the races tab filters by race and module"),
    dict(id="p46-range-max", file=CF, old="    return max(nums) if nums else None\n",
         new="    return min(nums) if nums else None\n", suites=M2,
         rule="P3: the level of a class ability is the larger of its class level and minimum level"),
    dict(id="p46-range-lo", file=CF, old="(lo is None or n >= int(lo))", new="(lo is None or n >= 0)", suites=M2 + UI,
         rule="P3: the range 'from' end"),
    dict(id="p46-ui-type-tab", file=TC, old="        if self.kind.currentIndex() != i:\n            self.kind.setCurrentIndex(i)\n",
         new="        pass\n", suites=UI, rule="P3: a type tab shows that type and its filters"),
    # ------------------------------------------------------------ P4 the module field
    dict(id="p46-module-missing", file=CF, old='    return str(chosen) in _values(entry, flt["field"])\n',
         new='    return not _values(entry, flt["field"]) or str(chosen) in _values(entry, flt["field"])\n', suites=M2,
         rule="P4: an entry without a module is NOT found by the module filter"),
    dict(id="p46-module-list", file="wp/catalog/data/modules.json", old='{\n   "id": "classic",\n   "name": "Classic"\n  },\n',
         new="", suites=M2, rule="P4: the module list Classic, Godbound, Ranniag (data)"),
    dict(id="p46-form-module", file="wp/app/data/forms.json", old='  "catalog.module": "code:modules",\n', new="",
         suites=M2, rule="P4: the entry forms choose the module from the list"),
    dict(id="p46-schema-common", file='wp/catalog/schema.py',
         old='        fields = tuple(c for c in common if c["name"] not in {f["name"] for f in own}) + tuple(own)\n',
         new='        fields = common + tuple(own)\n', suites=M2, rule="P4: module is a common field, once per form"),
]
