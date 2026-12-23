"""Break registry: package 81 (A rule corrections, B the AC hover, C stacks and vulnerability, D the shipped wheels)."""
PA = ("model/test_p81a.py",)
PB = ("ui/test_p81b.py",)
PC = ("model/test_p81c.py",)
PW = ("ui/test_p81c.py",)
PD = ("ui/test_p81d.py",)
PF = ("ui/test_p81f.py",)
PE = ("ui/test_p81e.py",)
KT, RD = "wp/app/key_table.py", "wp/app/radial_data.py"
EF, HP, RC = "wp/core/effects.py", "wp/model/hit_parts.py", "wp/commands/reaction_cmds.py"
AL, LT = "wp/core/ac_layers.py", "wp/app/ladder_text.py"
MC, AC = "wp/commands/mechanics_cmds.py", "wp/core/ac.py"
ZV, FV = "wp/model/ac_zones_view.py", "wp/model/formula_vars.py"

ENTRIES = [
    # ------------------------------------------------------------ A: rule corrections
    dict(id="p81-wear-counter", file=MC, old="        return itm.with_counter(it, max(0, c[0] - n))\n",
         new="        it = itm.with_counter(it, max(0, c[0] - n))\n", suites=PA,
         rule="A1: a thing with charges loses them INSTEAD of HP"),
    dict(id="p81-flank-mode", file=AC, old="lose_dex=mode in (FLAT_FOOTED, FLANK),", new="lose_dex=mode == FLAT_FOOTED,",
         suites=PA, rule="A3: the FLANK mode loses the dodge"),
    dict(id="p81-flank-cells", file=ZV, old="if e.target == target and e.cells and e.applies(ctx):",
         new="if e.target == target and e.cells:", suites=PA, rule="A3: cannot_be_flanked: the status changes nothing"),
    dict(id="p81-flank-condition", file=FV, old="        return not blk.cannot_be_flanked(ch)\n",
         new="        return True\n", suites=PA, rule="A3: the condition can_be_flanked reads cannot_be_flanked"),
    dict(id="p81-flank-modes", file=ZV, old="        out[acm.FLANK] = _flanked(ch, mc[acm.FLANK])\n",
         new="        pass\n", suites=PA, rule="A3: the flank number of the view loses the dodge too"),
    # ------------------------------------------------------------ B: the hover of a side of the AC
    dict(id="p81-hover-vulnerable", file=AL, old="    top = ac_total(ac_parts) - MARGIN\n", new="    top = 0\n", suites=PB,
         rule="B: a roll at AC - 10 or lower is the enemy's vulnerability"),
    dict(id="p81-hover-miss", file=AL, old="        out[0] = Range(miss.layer, top + 1, miss.hi)\n", new="        pass\n",
         suites=PB, rule="B: the miss range starts above the vulnerability"),
    dict(id="p81-hover-parry", file=LT, old="    if parry is not None and acl.ac_total(parry) != acl.ac_total(melee):",
         new="    if False:", suites=PB, rule="B: the second number (parry) has its own list"),
    dict(id="p81-hover-window", file="wp/ui/screen_blocks.py", old="lt.side(tr, *sides[cid]) if cid in sides else \"\")",
         new="\"\")", suites=PB, rule="B: the list stands on the hover of every side"),
    dict(id="p81-hover-modes", file="wp/ui/screen_blocks.py", old="            self.modes.setToolTip(lt.titled(tr, (",
         new="            str(lt.titled(tr, (", suites=PB, rule="B: flat-footed and touch have their lists"),
    # ------------------------------------------------------------ C: stacks, damage taken, Vulnerability
    dict(id="p81-stack-bonus", file=EF, old="out.extend(e.as_bonus(s.name, ctx) for e in effects_of(s))",
         new="out.extend(e.as_bonus(s.name, ctx) for e in s.effects)", suites=PC, rule="C1: a status x3 counts three times"),
    dict(id="p81-stack-own", file=EF, old="    return 1 if n <= 1 or uses_stacks(status) else n\n",
         new="    return 1 if n <= 1 else n\n", suites=PC, rule="C1: a status that reads stacks itself is not multiplied again"),
    dict(id="p81-stack-flags", file=EF, old="    if n == 1 or e.value == ALL or e.note == REPLACE or",
         new="    if n == 1 or e.note == REPLACE or", suites=PC, rule="C1: 'all' is no amount"),
    dict(id="p81-stack-tick", file="wp/core/tick.py", old="amount = max(0, -ef.tick_hp(s))", new="amount = max(0, -s.per_tick_hp)",
         suites=PC, rule="C1: damage by rounds counts N times"),
    dict(id="p81-stack-dice", file="wp/core/tick.py", old="dc.roll(ef.tick_dice(s))", new="dc.roll(s.per_tick_dice)",
         suites=PC, rule="C1: the dice by rounds count N times"),
    dict(id="p81-stack-mark", file=EF, old='    return " \\u00d7%d" % stacks if stacks > 1 else ""\n',
         new='    return ""\n', suites=PC, rule="C1: from 2 the number stands beside the name"),
    dict(id="p81-stack-row", file="wp/ui/status_list.py", old="            self.stack_row(m)\n",
         new="            m.stacks = []\n", suites=PW, rule="C1: the row 1 ... 9 is the first row of the menu"),
    dict(id="p81-stack-close", file="wp/ui/status_list.py", old="        menu.close()\n        return block.run",
         new="        return block.run", suites=PW, rule="C1: one click closes the menu"),
    dict(id="p81-taken-before-dr", file="wp/core/damage.py",
         old="amount = max(0, amount + int(added) - int(reductions.flat.get(part.dtype, 0)))",
         new="amount = max(0, amount - int(reductions.flat.get(part.dtype, 0))) + int(added)", suites=PC,
         rule="C2: the addition goes before DR"),
    dict(id="p81-taken-once", file=HP, old="        extra = number if i == at else 0\n", new="        extra = number\n",
         suites=PC, rule="C2: once per hit, not per part"),
    dict(id="p81-taken-negative", file=HP, old="    number = max(0, stg.value(ch, stg.DAMAGE_TAKEN))\n",
         new="    number = stg.value(ch, stg.DAMAGE_TAKEN)\n", suites=PC, rule="C2: never negative"),
    dict(id="p81-taken-line", file="wp/app/hit_data.py", old='    if added:                                   # package 81',
         new='    if False:                                   # package 81', suites=PW, rule="C2: its own line in the window"),
    dict(id="p81-vul-reactions", file=RC, old="    return max(0, min(mx, ch.reactions_current - dv.reaction_penalty(ch)))",
         new="    return max(0, min(mx, ch.reactions_current))", suites=PC, rule="C3: a spent reaction stays spent"),
    dict(id="p81-vul-spend", file=RC, old="    return replace(ch, reactions_current=have - n + dv.reaction_penalty(ch))",
         new="    return replace(ch, reactions_current=have - n)", suites=PC, rule="C3: spending while it hangs"),
    dict(id="p81-vul-shed", file="wp/commands/action_cmds.py",
         old="    left = replace(st, stacks=st.stacks - 1) if st.stacks > 1 else ef.deactivate(st)\n",
         new="    left = ef.deactivate(st)\n", suites=PC, rule="C3: one action takes one stack off"),
    dict(id="p81-vul-menu", file="wp/app/status_list.py", old="    if ch is None or not ch.in_combat or it.what != STATUS",
         new="    if ch is None or it.what != STATUS", suites=PW, rule="C3: offered in combat only"),
    # ------------------------------------------------------------ D: the shipped wheels
    dict(id="p81-wheel-empty-key", file=KT, old=" and not empty_menu(session, a))])", new=")])", suites=PD,
         rule="D: an empty wheel takes no key"),
    dict(id="p81-wheel-empty-full", file="wp/ui/hold_keys.py", old="if kt.is_menu(a) and not kt.empty_menu(session, a)), None)",
         new="if kt.is_menu(a)), None)", suites=PD, rule="D: the full window leaves the key of an empty wheel"),
    dict(id="p81-wheel-taken", file=KT, old='    return "" if taken_by(session, action) else ky.key_of(session.app, action)\n',
         new="    return ky.key_of(session.app, action)\n", suites=PD, rule="D: a used key is not taken away"),
    dict(id="p81-wheel-spell-fav", file=RD, old='"spell:" + s.spid not in ch.favorites, ', new="", suites=PD,
         rule="D: the favourite spells first"),
    dict(id="p81-wheel-spell-cast", file=RD, old="cast.get(s.spid, len(ch.log)),\n", new="0,\n", suites=PD,
         rule="D: then the last cast"),
    dict(id="p81-wheel-add", file="wp/settings/radial_menus.py", old="    return _save(app, rows + new, ids=",
         new="    return _save(app, new, ids=", suites=PD, rule="D: the own wheels stay when the standard ones are added"),
    dict(id="p81-wheel-note", file="wp/ui/radial_box.py", old='            out += " (%s)" % tr("menus.empty")\n',
         new="            pass\n", suites=PD, rule="D: an empty wheel says so in the settings"),
    # ------------------------------------------------------------ F: the name of the release
    dict(id="p81-name-title", file="wp/ui/window.py", old='self.tr("shell.title", app=app_name(), name=name or "-")',
         new='self.tr("shell.title", app="WipeFinder", name=name or "-")', suites=PF, rule="F: the name in the title"),
    dict(id="p81-name-log", file="wp/app/report_log.py", old="(about.app_name(), version.VERSION)",
         new='("WipeFinder", version.VERSION)', suites=PF, rule="F: the name in the head of the log"),
    dict(id="p81-name-empty", file="wp/app/about.py", old='return (name, str(build.get("release_file") or "").strip()) if name else ("", "")',
         new='return name, str(build.get("release_file") or "").strip()', suites=PF, rule="F: an empty release shows only the date"),
    dict(id="p81-name-list", file="Wp_claude/tools/installer/wipefinder.iss", old="UninstallDisplayName={#FullName}",
         new="UninstallDisplayName=WipeFinder", suites=PF, rule="F: the list of installed programs shows the name"),
    # ------------------------------------------------------------ E: Lite at its smallest scale
    dict(id="p81-lite-font", file="wp/ui/lite_window.py", old='int(max(shell["min_font_px"], SPEC[k] * self.scale))',
         new="int(SPEC[k] * self.scale)", suites=PE, rule="E: no text under 12 px at 80 %"),
    dict(id="p81-lite-head", file="wp/ui/lite_window.py", old='return max(qss.load_shell()["min_target"], int(SPEC["row"] * self.scale))',
         new='return int(SPEC["row"] * self.scale)', suites=PE, rule="E: the cross of a plate is 24 px at 80 %"),
]
