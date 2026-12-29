"""Package 95: the breaks of the message of several lines, and of what the package adds after it."""
L = ("ui/test_p95_lines.py",)
ENTRIES = [
    dict(id="p95-one", file="wp/roll20/page.py", old="    if text.startswith(ONE):\n", new="    if False:\n", suites=L, rule="[OWNER 28 Dec 23:38] ONE message of several lines"),
    dict(id="p95-crit", file="wp/app/roll_lines.py", old='return "" if reading else "*%s*" % fields[0]', new='return "*%s*" % fields[0]', suites=L,
         rule="[OWNER 23:41] the crit in words only while the reading is off"),
    dict(id="p95-half", file="wp/app/roll_lines.py", old='    if row.get("halved"): ', new="    if False: ", suites=L, rule="half of a damage is rounded once: one box"),
    dict(id="p95-dc", file="wp/app/roll_lines.py", old="if words is not None and dc is not None else []", new="if dc is not None else []", suites=L,
         rule="[OWNER 23:42] the DC only of a spell with a save"),
]
