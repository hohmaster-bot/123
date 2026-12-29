"""Package 96: the breaks of the new Lite, the wheels, the second panel of tabs and the reasons of the grey buttons."""
L, W = ("ui/test_p96_lite.py",), ("ui/test_p96_wheels.py",)
Z, G = ("ui/test_p96_sizes.py",), ("ui/test_p96_grey.py",)
ENTRIES = [
    dict(id="p96-rest-stays", file="wp/ui/lite_rest.py", old="            self.lite.open_rest(True)\n        return got\n", new="            self.lite.open_rest(False)\n        return got\n", suites=L,
         rule="[OWNER] the window with the tabs is closed only by its cross, its button or its key"),
    dict(id="p96-mask", file="wp/ui/lite_corner.py", old="                region += plate.block.region().translated(plate.pos() + plate.block.pos())\n",
         new="                region += QRegion(plate.geometry())\n", suites=L, rule="96.1: what is no button belongs to the game underneath"),
    dict(id="p96-through", file="wp/ui/lite_mode.py", old="        self.lite.show_passing()\n", new="", suites=L, rule="96.1 'Through': the plates get more transparent, the mark stands"),
    dict(id="p96-monitor", file="wp/ui/lite_corner.py", old='        return "%s@%s%dx%d/%s" % (self.look, name, a.width(), a.height(), kind[len(ENGINE):])\n',
         new='        return "%s@/%s" % (self.look, kind[len(ENGINE):])\n', suites=L, rule="96.1: the place of a part is remembered for each monitor"),
    dict(id="p96-blocks-back", file="wp/ui/lite_engine.py", old="        self.win.blocks = self.win.board.blocks\n", new="", suites=L,
         rule="back in the full window its own blocks answer"),
    dict(id="p96-ring-middle", file="wp/app/radial.py", old="    at, out = i * ring.step - sum(widths[:middle]) - widths[middle] / 2, []\n",
         new="    at, out = i * ring.step - sum(widths) / 2, []\n", suites=W, rule="ux2 L2: 'To another' stands straight over the lit part"),
    dict(id="p96-ring-more", file="wp/app/radial_ways.py", old="    if len(some) > most:\n", new="    if False:\n", suites=W, rule="ux2 L2: more than four creatures: the last place opens the list"),
    dict(id="p96-one-undo", file="wp/ui/beast_wheel.py", old="            win.session.join_next(key)\n            return play.damage", new="            return play.damage", suites=W,
         rule="one press = one undo: the hit and the damage of a creature"),
    dict(id="p96-row-release", file="wp/ui/strike_wheel.py", old="        self.spot, self.held_cell, self.last_pos = sw.Spot(), None, None\n        self.update()\n\n    def find_again",
         new="        self.update()\n\n    def find_again", suites=W, rule="96.2: on the row over the wheel the release of the key strikes nothing"),
    dict(id="p96-twice", file="wp/ui/ns_tabs.py", old="            other.bar.setCurrentIndex(other.tabs.index(was))\n", new="            pass\n", suites=Z,
         rule="96.3: never the same tab in both panels"),
    dict(id="p96-two-from", file="wp/ui/data/layout_spec.json", old='"two_tabs_from": 1738', new='"two_tabs_from": 1366', suites=Z, rule="ux2 L3: the second panel from width / scale 1738"),
    dict(id="p96-why", file="wp/ui/components.py", old="    button.setToolTip(\"\\n\".join(x for x in (why, own) if x))\n", new="    button.setToolTip(own or \"\")\n", suites=G,
         rule="point 5: a grey button always says its reason"),
]
