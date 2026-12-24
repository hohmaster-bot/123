"""Break registry: package 84 (techniques of a group, a status for N attacks, the free attack, a group that follows its
catalog, the combat log, organisations, the end of a mission)."""
MV, CN, RC, AC = "wp/model/maneuver_view.py", "wp/model/counted.py", "wp/model/records.py", "wp/commands/attack_cmds.py"
LEVEL = ("model/test_p84b.py",)
ATTACKS = ("model/test_p84d.py",)
CHAIN = ("model/test_p84f.py",)
ORG, BRANDS = "wp/model/organisations.py", ("model/test_p84k.py",)
WEAR, MISSION = "wp/model/mission.py", ("model/test_p84m.py",)
FT, ST, LOG = "wp/commands/fight_turn.py", "wp/app/steps.py", ("model/test_p84h.py",)

ENTRIES = [
    dict(id="p84-below-level", file=MV, old="        need = want if have < want else 0", new="        need = 0",
         suites=LEVEL, rule="0.5: a technique of a group does not open below its level"),
    dict(id="p84-weapon-level", file=MV, old="    return max(m.required_level, it.required_level)",
         new="    return m.required_level", suites=LEVEL, rule="0.5: the level the weapon needs counts too"),
    dict(id="p84-count-any-group", file=CN, old="    if gid is None:\n        return False\n    if gid == want:",
         new="    if gid is None:\n        return False\n    if gid:", suites=ATTACKS,
         rule="0.8: an attack outside the style takes nothing and gets nothing"),
    dict(id="p84-series-moves", file=AC, old="    step = 0 if holds else 1", new="    step = 1", suites=ATTACKS,
         rule="0.8: without the penalty the series does not move"),
    dict(id="p84-free-counts", file="wp/app/attack_rows.py", old="attack_rows(replace(counted.free(ch), iterative_count=0",
         new="attack_rows(replace(ch, iterative_count=0", suites=ATTACKS,
         rule="0.7: a free attack is the ordinary attack and gets nothing of the status"),
    dict(id="p84-record-old-group", file=RC, old="    if not allowed or r.group in allowed:\n        return r",
         new="    if True:\n        return r", suites=CHAIN,
         rule="0.9: a group the weapon no longer has counts as the automatic way"),
    dict(id="p84-catalog-not-followed", file="wp/app/session.py",
         old="        group_follow.follow(self, kind, params.get(\"eid\"))\n", new="", suites=CHAIN,
         rule="0.9: the sheet follows the player's catalog"),
    dict(id="p84-old-round-action", file=FT, old="    if same_round:\n        for name in",
         new="    if True:\n        for name in", suites=LOG,
         rule="L1: an action of a past round does not come back"),
    dict(id="p84-temp-lost", file=FT, old='KEEP = ("log", ', new='KEEP = ("temp_hp", "log", ', suites=LOG,
         rule="L1: what a line took from a layer goes back to that layer"),
    dict(id="p84-later-recomputed", file=ST,
         old="            return now, fight_turn.turn(now, back, done, line.after.combat_round == now.combat_round)",
         new="            return now, back", suites=LOG, rule="L1: nothing after the cancelled line is recomputed"),
    dict(id="p84-log-not-reset", file=ST, old="                self._fight = ()\n", new="                pass\n",
         suites=LOG, rule="L1: a new fight starts the log empty"),
    dict(id="p84-foreign-brand", file=ORG, old="    return next(iter(found.values())) if len(found) == 1 else None",
         new="    return next(iter(found.values())) if found else None", suites=BRANDS,
         rule="A2: two brands: no bonus of any"),
    dict(id="p84-quantity-zero", file=ORG, old="    if it.destroyed or it.quantity <= 0:", new="    if it.destroyed:",
         suites=BRANDS, rule="A2: a used up thing does not speak for its brand"),
    dict(id="p84-bag-counted", file=ORG, old="    return bool(it.base_buff or it.equipped or it.in_hands or it.pouch)",
         new="    return True", suites=BRANDS, rule="A2: the bag and plain things at base do not count"),
    dict(id="p84-one-roll-for-all", file=WEAR, old="                roll = dice.d100() if pct else 0",
         new="                roll = out['roll_values'][0] if out['roll_values'] else (dice.d100() if pct else 0)",
         suites=MISSION, rule="B: one roll for each thing"),
    dict(id="p84-brand-after-wear", file=WEAR, old="                if pct and roll <= pct:",
         new="                if pct and roll <= chance(replace(ch, items=tuple(items) + ch.items[len(items):]))[0]:",
         suites=MISSION, rule="B: the brand is looked at before the wear"),
    dict(id="p84-dead-log", file="wp/ui/fight_log_window.py",
         old="        self.destroyed.connect(_forget(win, self.session, self._heard, id(self)))\n", new="",
         suites=("ui/test_p84j.py",), rule="L2: a log that is gone is never called again"),
]
