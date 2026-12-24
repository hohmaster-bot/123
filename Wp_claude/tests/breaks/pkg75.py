"""Break registry: package 75 (design profiles by character, ARCH/settings.md; the spell and its status, RULES/buffs.md; the
thickness of the bars, UI/DESIGN_DECISIONS_2026-12-21b.md; the Lite mode, UI/DESIGN_SYSTEM.md 9, ARCH/surfaces.md)."""
A, AU, B, R = ("storage/test_pkg75a.py",), ("ui/test_p75a.py",), ("ui/test_p75b.py",), ("ui/test_p75d.py",)
DS, RA, SA = "wp/settings/designs.py", "wp/ui/run_action.py", "wp/app/status_add.py"
LM, LW = "wp/ui/lite_mode.py", "wp/ui/lite_window.py"
E, F = ("ui/test_p75e.py",), ("ui/test_p75f.py",)
CC, SB = "wp/commands/combat_cmds.py", "wp/model/spell_blocks.py"

ENTRIES = [
    # ------------------------------------------------------------ A: the design profiles
    dict(id="p75-enter", file=DS, old='    app = _show_content(app, content(app, rec["design"]))\n', new="", suites=A + AU,
         rule="A: opening a character applies its design"),
    dict(id="p75-own-cells", file=DS, old='    app = _show_own(app, rec.get("own", FrozenDict()))\n', new="", suites=A + AU,
         rule="A: the cells of the quick panel are the character's own"),
    dict(id="p75-own-content", file=DS, old="for k in NAMES + OWN_FIELDS if k in now}", new="for k in NAMES if k in now}",
         suites=A + AU, rule="A: the design carries no cells"),
    dict(id="p75-migrate-cells", file=DS, old="live_own(app) if not app.owner else st.freeze({})", new="st.freeze({})", suites=A + AU,
         rule="A: the old panel becomes the panel of every character"),
    dict(id="p75-shared", file=DS, old="    if len(users(app, app.design)) > 1:", new="    if False:", suites=A,
         rule="A: loading into a shared design makes an own copy"),
    dict(id="p75-used", file=DS, old="    if who or rec[\"id\"] == app.design:", new="    if False:", suites=A + AU, rule="A: a design somebody uses is not deleted"),
    # ------------------------------------------------------------ B: a spell and its status
    dict(id="p75-cast-on-self", file=RA, old="            params.update(dict(on_self=on, **(how or {})) if on else {})\n", new="",
         suites=B, rule="B: the cast starts the buff in the same command"),
    dict(id="p75-ask-self", file=RA, old="    if win is not None and spell_self.asks(sp) and not win.ask_on_self(sp.name):", new="    if False:",
         suites=B, rule="B: a spell that can go to somebody else asks On myself?"),
    dict(id="p75-own-only", file=SB, old="    return target == YOU or (reach.startswith(PERSONAL) and OTHERS not in reach)", new="    return False",
         suites=B, rule="B: a personal spell asks nothing"),
    dict(id="p75-reach-by-name", file=SB, old="    if not any(where):", new="    if False:", suites=B,
         rule="B: a spell learned by its name alone asks the catalog card"),
    dict(id="p75-already-on", file=CC, old='            if e.reason != "status_already_active":', new="            if True:", suites=B,
         rule="B: a cast while the status runs until ended is paid and warns of nothing"),
    dict(id="p75-cast-free", file="wp/ui/status_add.py", old='                         rows=self.spell["on_self"],', new="                         rows=(),",
         suites=B, rule="B: Cast in + Status starts the effect"),
    dict(id="p75-only-effect", file=SA, old='        return "spell_status", dict(how,', new='        return "cast_spell", dict(', suites=B,
         rule="B: Effect only takes no cost"),
    dict(id="p75-own-spells", file=SA, old="        out = _own_rows(session, text)\n", new="        out = []\n", suites=B,
         rule="B: + Status lists the statuses of the own spells"),
    dict(id="p75-tab-status", file="wp/ui/tab_spells.py", old='    if not names:\n        return tr("tabs_page.spells.status")\n',
         new='    if True:\n        return tr("tabs_page.spells.status")\n', suites=B, rule="B: the row names the linked status"),
    dict(id="p75-window-gone", file="wp/ui/window.py", old="        if self.gone: ", new="        if False: ", suites=B,
         rule="a dialog closed after the window breaks nothing"),
    # ------------------------------------------------------------ B2: the bars
    dict(id="p75-bars-even", file="wp/settings/data/settings_schema.json", old='"spirit": [280, 14]', new='"spirit": [280, 8]', suites=R,
         rule="B2: one thickness by default"),
    dict(id="p75-bars-locked", file="wp/ui/bar_tools.py", old=" or not self.block.session.editor_mode:", new=":", suites=R,
         rule="B2: the thickness changes only in the editor mode"),
    dict(id="p75-bars-group", file="wp/ui/resources_block.py", old="            w, h = self.flask(bs.ACCOUNT if rid in RES[\"account\"] or rid in account else kind)",
         new="            w, h = self.flask(bs.HP)", suites=R, rule="B2: every group has its own thickness"),
    # ------------------------------------------------------------ D: the Lite mode
    dict(id="p75-lite-both", file="wp/ui/window.py", old="        self.asleep = True\n",
         new="", suites=E+F, rule="D: the full window sleeps while Lite is on"),
    dict(id="p75-lite-hide", file=LM, old="        self.lite.hide()\n        if self.win.gone:",
         new="        if self.win.gone:", suites=E, rule="D: Lite goes when the full window comes"),
    dict(id="p75-lite-no-scale", file="wp/settings/store.py", old="    return FrozenDict(dict(gone, **{k: v for k, v in prof.items() if v is not None})) if gone else prof",
         new="    return prof", suites=E, rule="a lite profile without a scale (before the release) opens in the settings"),
    dict(id="p75-lite-pause", file=LM, old="{} if self.paused else self.wanted()",
         new="self.wanted()", suites=E, rule="D: the keys wait while one is chosen"),
    dict(id="p75-lite-warn", file=LM, old="            if taken:\n",
         new="            if False:\n", suites=E, rule="D: a taken key is named"),
    dict(id="p75-lite-way-back", file=LM, old="if on and not self.way_back():",
         new="if False:", suites=E, rule="D: clicks through only with a way back"),
    dict(id="p75-lite-mask", file=LW, old="        self.setMask(region)\n",
         new="", suites=E, rule="D: empty space passes the clicks"),
    dict(id="p75-lite-locked", file=LW, old="        if not self.lite.editing():\n            return None\n",
         new="", suites=F, rule="D: nothing moves outside the editor mode"),
    dict(id="p75-lite-snap", file=LW, old='near = int(SPEC["snap"] * self.scale) if plate.start is not None else 0',
         new="near = 0", suites=F, rule="D: a plate sticks to the edge of the screen"),
    dict(id="p75-lite-last-page", file="wp/settings/lite.py", old="    if len(rows) == 1:",
         new="    if False:", suites=E, rule="D: one page always stays"),
    dict(id="p75-lite-heal", file="wp/ui/lite_blocks.py", old="self.open_editor(HP) if button == HEAL else super()",
         new="super()", suites=F, rule="D: Healing = the click on HP"),
    dict(id="p75-flow-new", file="wp/ui/flow_layout.py", old="            widget.show()\n",
         new="            pass\n", suites=F, rule="a list rebuilt by a command keeps its height"),
    # ------------------------------------------------------------ C: the tests
    dict(id="p75-item-bonus", file="wp/model/sheet_targets.py", old="e.target in (wpn.ITEM_HP, wpn.ITEM_HARDNESS)]",
         new="e.target in (wpn.ITEM_HP,)]", suites=("model/test_pkg17.py",), rule="the hardness of an item is changed by statuses"),
]
