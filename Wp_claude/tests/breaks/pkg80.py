"""Break registry: package 80 part 0: own weapons without a group, another cost of a spell, a maneuver that is an attack,
the pages of the radial menu and of Lite, the place of the attack list."""
PA = ("ui/test_p80a.py",)
EC, AC = "wp/commands/edit_cmds.py", "wp/commands/attack_cmds.py"
MV, CC = "wp/model/maneuver_view.py", "wp/commands/combat_cmds.py"
LD, RD = "wp/app/lite_data.py", "wp/app/radial_data.py"
PD = ("core/test_p80_data.py",)
CIO, PC = "wp/storage/character_io.py", ("core/test_p80_compat.py",)

ENTRIES = [
    dict(id="p80-simple-group", file=EC, old="groups=(BASIC,)) if it.kind == WEAPON and not it.groups else it",
         new="groups=()) if it.kind == WEAPON and not it.groups else it", suites=PA,
         rule="0.1: a weapon saved without a group is a simple one and keeps its attack"),
    dict(id="p80-maneuver-default", file=MV,
         old="return bool(m.required_tags or m.to_hit) if m.counts_attack is None else bool(m.counts_attack)",
         new="return False if m.counts_attack is None else bool(m.counts_attack)", suites=PA,
         rule="0.8: weapon tags or a to-hit number: the tick is on by default"),
    dict(id="p80-maneuver-moves", file=AC,
         old="return commit(replace(ch, iterative_count=ch.iterative_count + 1), \"use_maneuver\",",
         new="return commit(ch, \"use_maneuver\",", suites=PA, rule="0.8: a maneuver that is an attack moves the series"),
    dict(id="p80-other-mana", file=CC,
         old="mana_cost, caster = up * int(rd.const(\"magic.metamagic_mana_per_circle\", ch)), mg.MAGE",
         new="caster = mg.MAGE", suites=PA, rule="0.6: a spell with another cost spends no mana"),
    dict(id="p80-other-pay", file=CC, old="        new, spent = _pay_other(new, spid, other)\n",
         new="        spent = (\"charges\", \"\", 1)\n", suites=PA, rule="0.6: the other cost is spent by the cast"),
    dict(id="p80-spell-page", file=LD, old="if not (none and p[\"id\"] == SPELL_PAGE))", new=")", suites=PA,
         rule="0.2: Lite shows the page of the spells only to a character who has spells"),
    dict(id="p80-menu-tabs", file=RD, old="    if m[\"source\"] == \"pages\" and not lite:", new="    if False:",
         suites=PA, rule="0.2: in the full window the menu of the pages holds its tabs"),
    dict(id="p80-attacks-place", file="wp/ui/attacks_part.py", old="        if not self.taken():\n            c = self.combat",
         new="        if False:\n            c = self.combat", suites=PA,
         rule="0.5: below 1920 the attacks stand under the statuses"),
    # ------------------------------------------------------------ 0b: files that later versions can open
    dict(id="p80-newer-fields", file=CIO, old="    lost = [] if app or later else None", new="    lost = None", suites=PC,
         rule="0b.3: an unknown field of a file that says its version = a newer version, not dropped"),
    dict(id="p80-newer-written", file=CIO, old="        raise StorageError(\"the file on the disk is of a newer version: it is not written over\")",
         new="        return", suites=PC, rule="0b.3: a file of a newer version is never written over"),
    dict(id="p80-app", file=CIO, old="\"app\": app_version.VERSION, \"character\"", new="\"character\"", suites=PC,
         rule="0b.3: every file says the version that made it"),
    dict(id="p80-keep-aside", file="wp/storage/newer.py", old="    shutil.copy2(path, out)\n", new="    pass\n", suites=PC,
         rule="0b.3: newer settings and catalogs are copied aside before the first write"),
    dict(id="p80-steps", file="wp/storage/upgrades.py", old="    while isinstance(at, int) and at not in done and at in STEPS[kind]:",
         new="    while False:", suites=PC, rule="0b.4: the steps of upgrades.py run before the decoding"),
    dict(id="p80-backup", file="wp/app/upkeep.py", old="            _copy(base, parts, made)\n", new="            os.makedirs(made)\n",
         suites=PC, rule="0b.5: the data is copied before the first start of another version"),
    dict(id="p80-moved", file="wp/catalog/store.py", old="            eid = self.meta.get(\"moved\", {}).get(eid) if self.meta else None",
         new="            eid = None", suites=PC, rule="0b.6: a renamed id finds its new entry"),
    dict(id="p80-only-add", file="wp/storage/character_io.py", old="    SpellStatus,\n", new="", suites=PC,
         rule="0b.1: nothing that was saved by the release disappears"),
    # ------------------------------------------------------------ A: where the data is, the log
    dict(id="p80-data-beside", file="wp/app/paths.py", old="        return os.path.join(program_dir(), INSTALLED)",
         new="        return home_data(name, home)", suites=PD, rule="A: the built program keeps its data beside the exe"),
    dict(id="p80-old-once", file="wp/app/paths.py", old="    if os.path.exists(os.path.join(base, ANSWER)) or",
         new="    if", suites=PD, rule="A: the question about the earlier data is asked once"),
    dict(id="p80-readonly", file="wp/ui/app.py", old="    if not paths.writable(base):", new="    if False:",
         suites=("ui/test_p80c.py",), rule="A: a folder that cannot be written gives a message, the program stops"),
    dict(id="p80-log-scrub", file="wp/app/report_log.py", old="    return _PATH.sub(", new="    return out\n    return _PATH.sub(",
         suites=PD, rule="A: no folder names in the log"),
    dict(id="p80-log-keep", file="wp/app/report_log.py", old="            for name in old[:-KEEP]:",
         new="            for name in ():", suites=PD, rule="A: the newest 10 log files stay"),
    # ------------------------------------------------------------ D: the program checks itself
    dict(id="p80-selftest-count", file="wp/catalog/store.py", old="                data[\"entries\"] += [_plain(e) for e in part.entries]",
         new="                data[\"entries\"] += [_plain(e) for e in part.entries][1:]", suites=("ui/test_p80d.py",),
         rule="D: the selftest counts every shipped catalog against its files"),
    # ------------------------------------------------------------ C: the installer
    dict(id="p80-iss-own-catalog", file="Wp_claude/tools/installer/wipefinder.iss",
         old="  if not KeepCat then\n    DelTree(S + '\\catalogs', True, True, True);", new="",
         suites=("storage/test_p80_installer.py",), rule="C: the own catalog is removed only when not kept"),
    dict(id="p80-iss-mutex", file="wp/ui/app.py", old='MUTEX = "WipeFinderAppMutex"', new='MUTEX = "WipeFinderMutex"',
         suites=("storage/test_p80_installer.py",), rule="C: the installer and the program name the same mutex"),
    dict(id="p80-newer-once", file="wp/ui/app.py", old="    if base != last and base in names and", new="    if base in names and",
         suites=("ui/test_p80b.py",), rule="0b: a newer last character is asked about once at the start"),
]
