"""Break registry: package 79: owner Q524 (the picks of a weapon in the hands), the big tabs on the whole window, the radial
menus (data, keys, holding a key, the wheel)."""
MA = ("model/test_pkg79a.py",)
MB = ("model/test_pkg79b.py",)
P0 = ("ui/test_p79a.py",)
PB = ("ui/test_p79b.py",)
PC = ("ui/test_p79c.py",)
PD = ("ui/test_p79d.py",)
RE, IT, BT = "wp/model/records.py", "wp/model/items.py", "wp/ui/big_tabs.py"
HK, GE, KT = "wp/ui/hold_keys.py", "wp/app/radial.py", "wp/app/key_table.py"

ENTRIES = [
    # ------------------------------------------------------------ 0: owner answers
    dict(id="p79-hands", file=RE, old="    if not itm.in_hand(item):\n        return \"\"\n", new="", suites=MA,
         rule="Q524: the picks of a weapon count only while it is in the hands"),
    dict(id="p79-auto-group", file=RE, old="return r.group if r is not None else mst.auto_way(ch, item)",
         new="return r.group if r is not None else \"\"", suites=MA, rule="Q524: with or without a record"),
    dict(id="p79-hp-shown", file=IT, old="min(it.hp_current, hp_max(it, picks))", new="it.hp_current", suites=MA,
         rule="Q524: HP is never shown above the maximum"),
    dict(id="p79-hp-kept", file=IT, old="    over = max(0, it.hp_current - old)", new="    over = 0", suites=MA,
         rule="Q524: switching off the activation does not eat what a pick gave"),
    # ------------------------------------------------------------ 0b: big tabs
    dict(id="p79-big-combat", file=BT, old="and not self.in_combat() and", new="and", suites=PB,
         rule="0b: never in combat"),
    dict(id="p79-big-narrow", file=BT, old="return mode == ALWAYS or (mode == SMALL and self.narrow())",
         new="return mode == ALWAYS or mode == SMALL", suites=PB, rule="0b: only a small window"),
    dict(id="p79-big-declined", file=BT, old="            self.declined.add(tab)\n", new="            pass\n", suites=PB,
         rule="0b: Fold is remembered for the tab"),
    # ------------------------------------------------------------ A: data and keys
    dict(id="p79-favorites", file="wp/app/quick_more.py", old="return marked or tuple(r for r in rows if r[\"available\"])",
         new="return tuple(r for r in rows if r[\"available\"])", suites=PC, rule="A: the marked maneuvers only"),
    dict(id="p79-pair", file=KT, old="if a != action and _together(a, action) and is_menu(a) == is_menu(action)",
         new="if a != action and _together(a, action)", suites=PC, rule="A: a key for a page and a menu is no conflict"),
    # ------------------------------------------------------------ B: holding a key
    dict(id="p79-hold", file=HK, old="(self.clock() - self.since) * MS >= rm.TIMES[\"hold_ms\"]:",
         new="(self.clock() - self.since) * MS >= 0:", suites=PD, rule="B: the menu opens after the hold time only"),
    dict(id="p79-stay", file=HK, old="        if only_menu and ms <= rm.TIMES[\"stay_ms\"] and not shown.lit():\n",
         new="        if False:\n", suites=PD, rule="B: a key with only a menu, tapped: the menu stays"),
    dict(id="p79-field", file=HK, old="    def ours(self, obj):\n", new="    def ours(self, obj):\n        return True\n",
         suites=PD, rule="B: a text field keeps its keys in the full window"),
    # ------------------------------------------------------------ C: the wheel
    dict(id="p79-top", file=GE, old="return int((angle(dx, dy) + step / 2) // step) % count",
         new="return int(angle(dx, dy) // step) % count", suites=MB, rule="C: the first sector is centred at the top"),
    dict(id="p79-middle", file=GE, old="if not ring.count or math.hypot(dx, dy) < ring.inner:", new="if not ring.count:",
         suites=MB, rule="C: the grey middle chooses nothing"),
    dict(id="p79-inside", file=GE, old="x = sx + sw - w if sx + sw - cx >= cx - sx else sx\n", new="x = right\n",
         suites=MB, rule="C: the plate with the details stays on the screen"),
    dict(id="p79-modal", file="wp/ui/radial_window.py",
         old="if self.lit_index is None or QApplication.activeModalWidget() is not None:",
         new="if self.lit_index is None:", suites=PD, rule="C: a question of the program came up: the release does nothing"),
]
