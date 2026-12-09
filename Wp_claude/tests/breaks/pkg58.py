"""Break registry: package 58 (combat and tab details: long spell statuses until ended (owner 2026-12-09), the
pressure control, injury heal, add an item, skills remove / sources, trigger notes, the attack list, the training tab,
pack warnings)."""
M = ("model/test_pkg58a.py",)
B = ("model/test_pkg58b.py",)
U = ("ui/test_p58.py",)

ENTRIES = [
    # P9: a spell status of more than 20 rounds is until ended (RULES/buffs.md "Long spell statuses")
    dict(id="p58-long-limit", file="wp/commands/status_cmds.py",
         old="    if n is None or n <= until_ended_over():", new="    if n is None or n < until_ended_over():",
         suites=M, rule="owner: 20 rounds or less keeps the timer (20 = timer, 21 = until ended)"),
    dict(id="p58-long-infinite", file="wp/commands/status_cmds.py",
         old="    return replace(st, duration=ef.INFINITE, full_ticks=0, remaining=0, nominal_rounds=int(n)), None",
         new="    return replace(st, nominal_rounds=int(n)), n",
         suites=M, rule="owner: more than 20 rounds = until ended, no countdown"),
    dict(id="p58-long-ally", file="wp/commands/status_cmds.py",
         old="    if source.startswith(SPELL):", new="    if False:",
         suites=M, rule="an ally's spell status of the spell catalog follows the same rule"),
    dict(id="p58-long-text", file="wp/commands/status_cmds.py",
         old='duration=ef.INFINITE, duration_text=str(getattr(sp, "duration", "") or ""), nominal_rounds=0)',
         new="duration=ef.INFINITE, nominal_rounds=0)",
         suites=M, rule="the original duration text is kept for the hover"),
    dict(id="p58-long-again", file="wp/commands/status_cmds.py",
         old="    if st.nominal_rounds or have.nominal_rounds:", new="    if False:",
         suites=M, rule="cast again after ended by hand: until ended again"),
    dict(id="p58-long-const", file="wp/rules_data/constants.json",
         old='{"id": "tick.spell_until_ended_over", "value": 20,', new='{"id": "tick.spell_until_ended_over", "value": 30,',
         suites=M, rule="the limit is the rule constant 20"),
    # P1: the pressure (morale scale) control
    dict(id="p58-morale-combat", file="wp/commands/morale_cmds.py",
         old="    if not ch.in_combat:\n        raise", new="    if False:\n        raise",
         suites=B + U, rule="defense.md: morale only while combat is active"),
    dict(id="p58-morale-clamp", file="wp/commands/morale_cmds.py",
         old="    scale = max(lo, min(hi, want))", new="    scale = want",
         suites=B + U, rule="defense.md: the scale is physically -10..+10"),
    dict(id="p58-morale-warn", file="wp/commands/morale_cmds.py",
         old='        info["warnings"] = ("morale_clamped",)', new="        pass",
         suites=B + U, rule="a number outside the scale warns"),
    dict(id="p58-morale-delta", file="wp/commands/morale_cmds.py",
         old="    want = ch.morale_scale + int(delta or 0) if", new="    want = int(delta or 0) if",
         suites=B + U, rule="-1 / +1 move the stored scale"),
    dict(id="p58-morale-mood", file="wp/app/views.py",
         old='    mood = ("losing" if scale <= int(rd.const("morale.losing_at")) else',
         new='    mood = ("losing" if scale < int(rd.const("morale.losing_at")) else',
         suites=B, rule="defense.md: at <= -5 'We are losing!'"),
    dict(id="p58-morale-row", file="wp/ui/combat_pressure.py",
         old='        self.setVisible(bool(m and m["active"]))', new="        self.setVisible(bool(m))",
         suites=U, rule="the pressure control only in combat"),
    # P2: injury heal
    dict(id="p58-injury-heal", file="wp/ui/tab_pages.py",
         old='            return None if row is None else self.run("remove_injury", injury_id=row[0])',
         new="            return None", suites=U, rule="GP21: the heal button removes the injury (remove_injury)"),
    dict(id="p58-injury-permanent", file="wp/commands/resource_cmds.py",
         old='    info = {"warnings": ("injury_permanent",)} if gone.permanent else {}', new="    info = {}",
         suites=B + U, rule="injuries.md: a permanent injury is narrative only: warned"),
]
