"""Package 95R: the breaks of the one look of the rolls, of the reading of the own throw and of what lasts for one roll."""
L, W = ("ui/test_p95r_look.py",), ("ui/test_p95r_read.py",)
R, B = ("ui/test_p95r_rules.py",), ("app/test_p95r_read.py",)
ENTRIES = [
    dict(id="p95r-default", file="wp/settings/data/settings_schema.json", old='"type": "enum", "default": "lines", "allowed": ["rolls", "labels", "lines"]',
         new='"type": "enum", "default": "rolls", "allowed": ["rolls", "labels", "lines"]', suites=L, rule="[OWNER 28 Dec 11:53] one look for everybody who never chose"),
    dict(id="p95r-creature", file="wp/app/creature_rolls.py", old="_its(block, rt.d20(full, total, fmt=fmt), fmt))", new="_its(block, rt.d20(full, total), fmt))", suites=L,
         rule="A2: a check of a creature has the look too"),
    dict(id="p95r-space", file="wp/app/roll_line.py", old='    text = "[[%s ]]" % formula\n', new='    text = "[[%s]]" % formula\n', suites=L,
         rule="A3: a space before the closing brackets"),
    dict(id="p95r-others", file="wp/roll20/page.py", old="m.classList.contains(s.own) && m.querySelectorAll", new="m.querySelectorAll", suites=B,
         rule="B1: never the messages of others"),
    dict(id="p95r-certain", file="wp/roll20/page.py", old="found.length === owed + 1", new="found.length >= 1", suites=B, rule="B2: not certain which is which = not read"),
    dict(id="p95r-owed", file="wp/roll20/page.py", old="    if (mine().filter(whole).length <= owed) continue;\n", new="    if (mine().filter(whole).length < 1) continue;\n", suites=B,
         rule="B2: two throws quickly one after another keep their order"),
    dict(id="p95r-off", file="wp/app/roll_read.py", old='    return bool(session.setting(SETTING)) and session.setting("roll_target") == "roll20"\n', new="    return True\n", suites=W,
         rule="B3: off by default, only with the throws into Roll20"),
    dict(id="p95r-hint", file="wp/app/roll_read.py", old="    more, hint = rt.confirm_bonus(row), rt.crit_hint(row)\n", new="    more, hint = 0, 0\n", suites=W, rule="RULES/combat.md Crit: x3 +4 to the confirmation"),
    dict(id="p95r-range", file="wp/app/roll_read.py", old='dice[0] >= row["crit_range"]', new="dice[0] >= 20", suites=W, rule="C2: the crit range of THIS attack"),
    dict(id="p95r-ac-end", file="wp/app/roll_read.py", old="        s.ac, s.fought = None, False\n", new="        s.fought = False\n", suites=W, rule="C2: the AC is emptied at the end of the fight"),
    dict(id="p95r-one-step", file="wp/app/steps.py", old="        self._undo, self._redo = undo, redo\n", new="", suites=W, rule="C1: the number read is in the step of its throw"),
    dict(id="p95r-first-only", file="wp/model/twf.py", old="strike, lights = lambda c: av.attack(counted.later(c), off_rec)", new="strike, lights = lambda c: av.attack(c, off_rec)", suites=R,
         rule="C5: with two weapons only the first roll has it"),
    dict(id="p95r-five", file="wp/catalog/data/statuses/classic.json", old="5 * max(1, floor(level / 5))", new="5 * floor(level / 5)", suites=R,
         rule="[OWNER 28 Dec 11:51] at least +5"),
    dict(id="p95r-largest", file="wp/app/miss_chance.py", old="return max(found, key", new="return min(found, key", suites=R, rule="C4: the largest N counts"),
]
