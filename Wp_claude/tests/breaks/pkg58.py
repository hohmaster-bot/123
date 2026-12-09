"""Break registry: package 58 (combat and tab details: long spell statuses until ended (owner 2026-12-09), the
pressure control, injury heal, add an item, skills remove / sources, trigger notes, the attack list, the training tab,
pack warnings)."""
M = ("model/test_pkg58a.py",)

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
]
