"""Break registry: package 79b: making an own thing (the view of a type), the catalog list, icons, copying rolls, the
iteration of attacks."""
PA = ("ui/test_p79ba.py",)
PB = ("ui/test_p79bb.py",)
PC = ("ui/test_p79bc.py",)
PD = ("ui/test_p79bd.py",)
PE, PF = ("ui/test_p79be.py",), ("ui/test_p79bf.py",)
RT, RC, IT = "wp/app/roll_text.py", "wp/ui/roll_copy.py", "wp/model/iterative.py"
IC, QS = "wp/app/icons.py", "wp/theme/qss.py"
AV, AKD, CR = "wp/model/attack_view.py", "wp/model/attack_kind.py", "wp/app/create.py"
TC, AC = "wp/commands/catalog_take_cmds.py", "wp/commands/active_cmds.py"
GS, MV = "wp/model/group_sources.py", "wp/model/maneuver_view.py"
MA, BA = "wp/commands/maneuver_cmds.py", "wp/commands/base.py"
CC, PU = "wp/app/catalog_columns.py", "wp/app/purchases.py"

ENTRIES = [
    # ------------------------------------------------------------ A: making an own thing
    dict(id="p79b-card-hit", file=AV, old="        return item.attack_stat\n", new="        pass\n", suites=PA,
         rule="A2: the stat to hit on the weapon card"),
    dict(id="p79b-card-damage", file=AKD, old="        own_stat = item.damage_stat or None\n", new="        pass\n",
         suites=PA, rule="A2: the damage stat on the weapon card"),
    dict(id="p79b-default-group", file=CR, old="    for k, v in VIEWS[view].get(\"default\", {}).items():",
         new="    for k, v in ():", suites=PA, rule="A4: an own weapon without a group still has its attack"),
    dict(id="p79b-use-button", file=TC, old="    return usage, (ClassActive(\"use\", name, \"\", spend),)",
         new="    return usage, ()", suites=PA, rule="A1: an own ability spends what its form says"),
    dict(id="p79b-short", file=AC, old="        if have is None or have < n:", new="        if have is None:",
         suites=PA, rule="A1: not enough of the resource = refused"),
    # ------------------------------------------------------------ B: own styles and weapon groups
    dict(id="p79b-group-sync", file=BA, old="            state = gs.sync(before, state)", new="            pass", suites=PB,
         rule="B: the group on the sheet brings its maneuvers and stances"),
    dict(id="p79b-group-level", file=MV, old="mst.level(ch, m.required_group) < m.required_level", new="False", suites=PB,
         rule="B: a maneuver below its level is unavailable"),
    dict(id="p79b-group-own", file=MA, old="    if m.required_group:", new="    if False:", suites=PB,
         rule="B: what the group brings is edited and removed in the group"),
    dict(id="p79b-group-gone", file=GS, old="        elif k in want:", new="        else:\n            out.append(x)\n        if False:",
         suites=PB, rule="B: the group taken off = its maneuvers go"),
    # ------------------------------------------------------------ C: the list of the catalog
    dict(id="p79b-empty-col", file=CC, old="if c == \"name\" or any(x[i].text for x in cells.values())]", new="]",
         suites=PC, rule="C: a column only when a row has something for it"),
    dict(id="p79b-order", file=CC, old="    if kind == \"armor_shields\":                    # first", new="    if False:  # first",
         suites=PC, rule="C: armor from light to heavy, then shields"),
    dict(id="p79b-twice", file=CC, old="            out.setdefault(g, []).append(r)", new="            out.setdefault(g, []).append(r)\n            break",
         suites=PC, rule="C: a weapon of two groups stands under both"),
    dict(id="p79b-missing", file=CC, old="return 0 if have is None or cost <= have else cost - have", new="return 0",
         suites=PC, rule="C: not enough = the warning colour and how much"),
    dict(id="p79b-price-short", file=PU, old="        return price_of(ch, pid, p), e", new="        return None, e",
         suites=PC, rule="C: the price is said when there is not enough training"),
    # ------------------------------------------------------------ D: the small pictures
    dict(id="p79b-group-icon", file=IC, old="if found and found.get(\"icon\"):", new="if False:",
         suites=PD, rule="D: without an own picture the one of the weapon group"),
    dict(id="p79b-squares", file=IC, old="\"heavy\": \"medium\", \"tower\": \"heavy\"", new="\"heavy\": \"light\", \"tower\": \"heavy\"",
         suites=PD, rule="D: a heavy shield is yellow"),
    dict(id="p79b-uses", file=IC, old="return \"%d/%d\" % (u.charges_current, u.charges_max) if u and u.charges_max else \"\"",
         new="return \"\"", suites=PD, rule="D: a base buff that is used says its uses"),
    dict(id="p79b-icon-size", file=QS, old="float(toks[\"font_body\"]) * shell[\"icon_px\"] / shell[\"icon_text_px\"]",
         new="float(shell[\"icon_px\"])", suites=PD, rule="D: the picture grows with the text"),
    dict(id="p79b-chooser", file="wp/ui/form_dialog.py", old="                self._pictures(w)", new="                pass",
         suites=PD, rule="D: the forms choose the picture by its look"),
    # ------------------------------------------------------------ E: copying a roll for Roll20
    dict(id="p79b-roll-clean", file=RT, old="    return SPACES.sub(\" \", FORBIDDEN.sub(\" \", str(text))).strip()",
         new="    return str(text)", suites=PE, rule="E2: the signs Roll20 reads never stand in a name"),
    dict(id="p79b-roll-threat", file=RT, old="    head = \"%scs>%d\" % (die(), row[\"crit_range\"])", new="    head = die()",
         suites=PE, rule="E1: the present crit range of the weapon"),
    dict(id="p79b-roll-zero", file=RT, old="    if not value:\n        return \"\"", new="    if value is None:\n        return \"\"",
         suites=PE, rule="E1: parts of 0 are left out"),
    dict(id="p79b-roll-combat", file=RC, old="    if session.view(\"combat\")[\"in_combat\"] or not rows[0][\"available\"]:",
         new="    if True:", suites=PE, rule="E4: out of combat copying counts nothing"),
    dict(id="p79b-roll-button", file=RC, old="    if not win.session.setting(\"roll_button_copies\"):", new="    if False:",
         suites=PE, rule="E4: the setting switches the copy of the button off"),
    # ------------------------------------------------------------ F: the iteration of attacks
    dict(id="p79b-iter-last", file=IT, old="    return int(steps[min(max(0, int(count)), len(steps) - 1)])",
         new="    return int(count)", suites=PF, rule="F: +0 / -5 / -10 / -20 and the last one stays"),
    dict(id="p79b-free-unqualified", file="wp/commands/attack_cmds.py", old="    if av.qualification(ch, record, item):",
         new="    if False:", suites=PF, rule="F: not qualified = no free attacks"),
    dict(id="p79b-free-count", file="wp/app/attack_rows.py", old="replace(ch, iterative_count=0, attacks=attacks)",
         new="replace(ch, attacks=attacks)", suites=PF, rule="F: a free attack takes no iterative penalty"),
    dict(id="p79b-series-lit", file="wp/ui/attack_list.py", old="            b.setChecked(i == now)",
         new="            b.setChecked(i == 0)", suites=PF, rule="F: the button of the next attack is lit"),
]
