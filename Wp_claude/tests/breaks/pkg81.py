"""Break registry: package 81 (A rule corrections, B the AC hover, C stacks and vulnerability, D the shipped wheels)."""
PA = ("model/test_p81a.py",)
PB = ("ui/test_p81b.py",)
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
]
