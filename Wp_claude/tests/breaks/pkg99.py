"""Queue task 70 (package 99): the breaks of the price of a cast and of the builder of own things."""
C = ("model/test_p99_cast.py",)
ENTRIES = [
    dict(id="p99-split", file="wp/rules_data/cast_times.json", old='"preset": "complete_round", "split": "full_round"', new='"preset": "full_round"', suites=C,
         rule="[OWNER 29 Dec 21:27] one round = 4 actions, split over the rounds"),
    dict(id="p99-peace", file="wp/commands/combat_cmds.py", old="    if not ch.in_combat:                       # owner 29 Dec", new="    if False:                       # owner 29 Dec",
         suites=C, rule="[OWNER 29 Dec 21:29] outside a fight a cast adds no overload"),
    dict(id="p99-long", file="wp/model/cast_time.py", old=" if price.long or price.rounds > 1 else price.actions", new=" if price.rounds > 1 else price.actions", suites=C,
         rule="minutes and hours: the highest overload, 4"),
    dict(id="p99-come", file="wp/commands/combat_cmds.py", old=" if not longer else (new, cast_more.call(new, calls)[1])", new="", suites=C,
         rule="the creatures come when the cast is finished"),
    dict(id="p99-over", file="wp/commands/gear_cmds.py", old="actions_current=None, casting={})", new="actions_current=None)", suites=C,
         rule="the end of the fight clears an unfinished cast"),
]
