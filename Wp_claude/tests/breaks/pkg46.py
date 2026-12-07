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
    dict(id="p46-option-feat", file="wp/model/races.py", old='                option=str(a.get("option", "")))',
         new='                option="")', suites=M1, rule="Q342: a cut ability carries its option"),
    dict(id="p46-option-pack-warn", file="wp/commands/pack_cmds.py",
         old='if pack.get("pack_kind") in (CLASS_LEVEL, CLASS_OPTION) else {}',
         new='if pack.get("pack_kind") == CLASS_LEVEL else {}', suites=M1,
         rule="Q342: a class option pack result lists the class warnings"),
    dict(id="p46-tauma-pack", file=PK,
         old='    "class_abilities:koldun_tauma_shield",\n    "class_abilities:koldun_tauma_barrier"\n',
         new='    "class_abilities:koldun_tauma_shield"\n', suites=M1,
         rule="Q342: the pack 'Taumaturgija' = Shchit + Bar'er"),
    dict(id="p46-tower-number", file=AB, old='     "formula": "2 * max(0, professionalism - 1)"',
         new='     "formula": "2 * professionalism"', suites=M1,
         rule="Q339: the tower slots number 1 -> 0, 2 -> 2, 3 -> 4"),
    dict(id="p46-no-skill-points", file=CV, old='{"id": ci.cid, "name": ci.name, "hit_die": ci.hit_die,\n',
         new='{"id": ci.cid, "name": ci.name, "hit_die": ci.hit_die, "skill_points": "",\n', suites=M1 + (
             "model/test_pkg45c.py",), rule="Q337: no skill points in the class view"),
]
