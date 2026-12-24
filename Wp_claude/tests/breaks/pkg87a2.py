"""Break registry: package 87A2 (the renegade's secrets; the gifts of the GM; spells with a roll; the ways of moving)."""
A = ("model/test_p87a2a.py",)
U = ("ui/test_p87a2u.py",)
G = ("core/test_p87b_gm.py",)
C = ("ui/test_p87c.py",)
M = ("ui/test_p87m2.py",)
H = ("core/test_p87e_settings.py",)
T = ("core/test_p87e_crash.py",)

ENTRIES = [
    dict(id="p87a2-grade-lost", file="wp/model/grades.py", old="    return max(mine, gift, key=GRADES[what].index)",
         new="    return mine", suites=A, rule="A1: a talent that gives an armor grade counts like a bought one"),
    dict(id="p87a2-tick-stays", file="wp/ui/run_action.py", old="        session.cast_ticks = ()\n", new="        pass\n", suites=U,
         rule="A5 group 3: a tick is good for one cast"),
    dict(id="p87a2-charge-stays", file="wp/ui/roll_copy.py", old='more = {"ends": moment.ends} if moment.ends else {}',
         new="more = {}", suites=U, rule="A5 group 2: the damage of the charged hand ends the charge"),
    dict(id="p87a2-buff-hides", file="wp/app/strikes.py", old='    return got if row and row["hit"] and (', new='    return got if row and (',
         suites=U, rule="A5: a press without a roll to hit is not the last attack"),
    dict(id="p87a2-gift-on-top", file="wp/app/creation.py", old='0 if step.get("gm") and not (paid - things) & refs else 1',
         new="1", suites=G, rule="B: a gift is the base, what is bought stands on it"),
    dict(id="p87a2-gift-paid", file="wp/app/creation_gm.py", old="    rich = replace(ch, training=PLENTY, coins=PLENTY)",
         new="    return character_dispatch(ch, command, **params)\n    rich = ch", suites=G, rule="B: a gift costs nothing"),
    dict(id="p87a2-spell-one-cell", file="wp/app/radial_ways.py", old='    if row["dice"] or row["damage"] or row["parts"]:\n        text',
         new="    if False:\n        text", suites=C, rule="C3: two circles for a spell with a roll to hit"),
    dict(id="p87a2-old-teleport", file="wp/storage/entry_fill.py", old="    ch = _spells(ch, app) if app and ch.spells else ch\n", new="",
         suites=C, rule="C2, D2: the spells of an older file learn the roll to hit and lose the mark of a movement"),
    dict(id="p87a2-step-moves", file="wp/commands/move_cmds.py", old="    new = mvt.moved(new) if w.moves else new\n",
         new="    new = mvt.moved(new)\n", suites=M, rule="D1: a step of 5 feet is no movement"),
    dict(id="p87a2-price-moves", file="wp/commands/move_cmds.py", old="    new = mvt.moved(new) if w.moves else new\n",
         new="    new = mvt.moved(new, info.get(\"actions\", 1)) if w.moves else new\n", suites=M,
         rule="D1: one press = one movement, whatever its price"),
    dict(id="p87a2-list-of-nothing", file="wp/ui/status_blocks.py", old="        if not need and self.count():",
         new="        if False:", suites=U, rule="the reminders without room are folded, never a list of 0 px"),
    dict(id="p87a2-settings-raw", file="wp/settings/heal.py", old="        if v is None or like is not None and not _fits(v, like):\n            continue\n",
         new="", suites=H, rule="E1: a field that cannot be read = its default"),
    dict(id="p87a2-fist-no-die", file="wp/model/attack_view.py", old="    return _fist() if record.item == UNARMED else",
         new="    return _fist() if not record.item else", suites=A, rule="owner: the fist has 1d3 without its card too"),
    dict(id="p87a2-demo-bare", file="wp/ui/demo.py", old="    session.new_player(name)", new="    session.new(name)",
         suites=("core/test_p82_creation.py",), rule="owner: a new hero is right however it is made"),
    dict(id="p87a2-strip-lost", file="wp/settings/heal.py", old="    if name == STRIPS:\n", new="    if name is STRIPS and not rows:\n",
         suites=H, rule="E1: the second strip of the player is kept"),
    dict(id="p87a2-crash-silent", file="wp/app/crash_trace.py", old="            faulthandler.enable(file=self.file, all_threads=True)\n",
         new="", suites=T, rule="E2: a crash leaves its lines"),
    dict(id="p87a2-shutdown-crash", file="wp/app/crash_trace.py", old="    if lines and lines[-1] == CLOSING:\n        return ()\n",
         new="", suites=T, rule="E2: closing by Windows is no crash"),
    dict(id="p87a2-crash-names", file="wp/app/report_log.py", old="(self._now(), kind, scrub(text, self.roots))", new="(self._now(), kind, text)",
         suites=T, rule="E2: the log is cleaned of folder names"),
]
