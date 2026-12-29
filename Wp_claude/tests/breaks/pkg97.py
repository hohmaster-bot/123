"""Package 97: the breaks of the six styles, of the painters and of the window of the first setup."""
K, U = ("ui/test_p97_skins.py",), ("ui/test_p97_setup.py",)
BASE, SETUP = "wp/ui/skins/base.py", "wp/ui/setup_window.py"
ENTRIES = [
    dict(id="p97-order", file="wp/theme/themes.py", old='PLAIN: ("light", "dark", "grey_blue")', new='PLAIN: ("dark", "light", "grey_blue")', suites=K, rule="A2.1: one list, the plain styles first: Light, Dark, Blue"),
    dict(id="p97-unknown", file="wp/ui/skins/__init__.py", old="    if name not in PAINTERS:\n        return None\n", new="    if name not in PAINTERS:\n        name = \"gold\"\n", suites=K,
         rule="1.3: a style without a painter (an old one, one of a later version) is calm"),
    dict(id="p97-closer", file="wp/ui/ns_button.py", old="            if wide > room and (room - wide) / n", new="            if False and (room - wide) / n", suites=K, rule="C1: a word of a button is not cut because the letters of a skin are wider"),
    dict(id="p97-title-line", file="wp/theme/qss.py", old='_px(float(out["line_label"]) - 1)', new='_px(float(out["line_label"]) + 6)', suites=K, rule="6.2: no box moves with the style"),
    dict(id="p97-key", file=BASE, old='        edge = min(KEY * self.scale, r.height() / 6) if key else 0\n', new="        edge = 0\n", suites=K, rule="ux5: a key has a thick lower edge, a flat one has none"),
    dict(id="p97-off", file=BASE, old="        elif st.off or st.dash:\n            self.empty(p, r, st)\n", new="", suites=K, rule="stage 2: what cannot be pressed is flat and hatched"),
    dict(id="p97-overlay", file="wp/theme/themes.py", old='**(out.get("overlay") or {}))', new="**{})", suites=K, rule="4.1: Lite of the parchment is light words on dark glass"),
    dict(id="p97-skip", file=SETUP, old="            elif key not in self.before and key in values:\n", new="            elif False:\n", suites=U, rule="B5: Skip = the start values: nothing is stored"),
    dict(id="p97-example-stays", file=SETUP, old="        shutil.rmtree(self.folder, ignore_errors=True)\n\n\nclass SetupWindow", new="\n\nclass SetupWindow", suites=U, rule="B3: the example leaves nothing behind"),
    dict(id="p97-example-follows", file=SETUP, old="        self.waiting.start(0)                        # the press is seen first, then the example follows\n", new="", suites=U, rule="B3: the example changes with every choice"),
    dict(id="p97-order-start", file="wp/ui/creation_start.py", old="    if setup:\n", new="    if False:\n", suites=U, rule="B1: the setup comes before the creation of the first hero"),
    dict(id="p97-price", file="wp/ui/ns_training.py", old='max(round(WIDTHS["price"] * scale), nw.natural(b, 0))', new='round(WIDTHS["price"] * scale)', suites=U, rule="C1: a button is as wide as its word"),
    dict(id="p97-bare", file="wp/ui/ns_training.py", old='nk.paint(nk.Button(line.name, "flat"), "bare", True)', new='nk.Button(line.name, "b")', suites=U, rule="C2: the name of a row is no button with a frame"),
]
