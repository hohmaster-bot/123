"""Package 94B: the breaks of the repaired main screen and of the two rules of the owner."""
S, P = ("ui/test_p94b_screen.py",), ("ui/test_p94b_parts.py",)
R = ("model/test_p94b_rules.py",)
ENTRIES = [
    dict(id="p94b-natural", file="wp/model/attack_view.py", old="        ids += (natural.GROUP,)\n", new="        ids += ()\n", suites=R,
         rule="[OWNER 28 Dec 16:27] the unarmed strike is a natural attack"),
    dict(id="p94b-enchanted", file="wp/rules_data/maneuvers.json", old='"enchanted": ["trip", "disarm", "sunder"]', new='"enchanted": ["trip", "disarm"]',
         suites=R, rule="[OWNER 28 Dec 13:08] the enchantment counts for sunder"),
    dict(id="p94b-base-id", file="wp/model/class_view.py", old="    if f.fid in _entries():\n        return f.fid\n", new="", suites=R,
         rule="an id of the catalog that ends with a number is no repeated copy"),
    dict(id="p94b-touch", file="wp/model/touch_first.py", old="and not movement.uses(ch, MADE)", new="", suites=R,
         rule="volshebnik.txt: only the FIRST natural attack of a round goes against the touch AC"),
    dict(id="p94b-beast-turn", file="wp/commands/beast_cmds.py", old='    n = r["turn_low"] if bs.low(ch) else r["turn"]\n', new='    n = r["turn"]\n', suites=R,
         rule="koldun.txt 336: one token more while the pressure is below 0"),
    dict(id="p94b-beast-hp", file="wp/commands/beast_cmds.py", old="rolled = [d.size] + ", new="rolled = [1] + ", suites=R,
         rule="[OWNER 28 Dec 16:35] the first hit die of the beast is at its maximum"),
    dict(id="p94b-join", file="wp/app/steps.py", old="        self._undo.pop()\n        first = self._undo[-1][0]\n", new="        first = self._undo[-1][0]\n", suites=S,
         rule="ux4 V1.3: presses within 1.5 s are one step of the undo"),
    dict(id="p94b-plain-again", file="wp/ui/ns_attacks.py", old="        self.chosen, self.with_what = PLAIN, rid\n", new="        self.with_what = rid\n", suites=S,
         rule="ux5 K8: after the strike the usual attack is chosen again"),
    dict(id="p94b-message", file="wp/ui/ns_combat.py", old="        for w in (self.first, self.second, self.third):", new="        for w in (self.first, self.second, self.third, self.message):",
         suites=S, rule="ux2 R8: the message of a throw takes no height"),
    dict(id="p94b-words", file="wp/i18n/i18n.py", old='    return abbreviations.said(text) if lang == "ru" else text\n', new="    return text\n", suites=P,
         rule="[OWNER 28 Dec 12:38] the abbreviations as each is used to"),
    dict(id="p94b-scale", file="wp/ui/auto_scale.py", old="            best = max(best, s)\n", new="            best = WHOLE\n", suites=P,
         rule="ux2 R2: the largest step that fits the window"),
    dict(id="p94b-shed", file="wp/ui/vulnerable.py", old="    if n < 0 and sf.can_shed(s.character):", new="    if False:", suites=P,
         rule="ux2 R5: in a fight one is taken off for an action"),
]
