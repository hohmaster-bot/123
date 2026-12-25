"""Break entries of package 90 (see break_check.py)."""
O = ["ui/test_p90_once.py"]
ENTRIES = [
    dict(id="p90-catalog-once", file="wp/catalog/store.py", old="    if hit is None or hit[0] != sign:", new="    if True:",
         suites=O, rule="a shipped catalog is read once while its files are the same"),
    dict(id="p90-catalog-changed", file="wp/catalog/store.py", old="    if hit is None or hit[0] != sign:", new="    if hit is None:",
         suites=O, rule="a changed catalog file is read again"),
    dict(id="p90-rows-once", file="wp/app/attack_rows.py", old="@cached\ndef _raw(ch):", new="def _raw(ch):",
         suites=O, rule="the rows of the attacks are counted once"),
    dict(id="p90-rows-copy", file="wp/app/attack_rows.py", old='if r["way"] else dict(r) for r in attacks', new='if r["way"] else r for r in attacks',
         suites=O, rule="a row handed out is a copy"),
    dict(id="p90-demo-quiet", file="wp/ui/files_ui.py", old="self.win.asleep = self.win.asleep, True ", new="self.win.asleep = self.win.asleep, False ",
         suites=O, rule="the demo hero is drawn once"),
    dict(id="p90-look-once", file="wp/theme/qss.py", old="@functools.lru_cache(maxsize=None)\ndef _read", new="def _read",
         suites=O, rule="the look file is read once"),
]
