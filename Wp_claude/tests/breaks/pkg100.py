"""Package 100 (queue task 80): the breaks of the drives, the notes, the tones of the statuses, the air round the words."""
D, L, T, K = ("model/test_p100_drives.py",), ("ui/test_p100_life.py",), ("model/test_p100_tone.py",), ("ui/test_p100_look.py",)
ENTRIES = [
    dict(id="p100-steps", file="wp/commands/drive_cmds.py", old="    return step * int(", new="    return bool(step) * int(", suites=D, rule="every step of a drive is paid: 0 to 2 = 6 comfort"),
    dict(id="p100-free", file="wp/commands/drive_cmds.py", old="0 if free else price(", new="price(", suites=D, rule="the editor mode costs nothing"),
    dict(id="p100-types", file="wp/app/story_rows.py", old="enumerate(mine or [None])", new="enumerate(mine)", suites=L, rule="all types of the catalog are shown, with a record or without"),
    dict(id="p100-grey", file="wp/app/story_rows.py", old="session.character.comfort_current >= cost", new="True", suites=L, rule="not enough comfort: the digit is grey with the reason"),
    dict(id="p100-hero", file="wp/ui/ns_rows.py", old=" and self.session.name == hero:", new=":", suites=L, rule="words left in a field do not go to another hero"),
    dict(id="p100-both", file="wp/app/story_rows.py", old='if r.view["quest_state"] != NONE:', new="if False:", suites=L, rule="the taken quests of the drives stand in Narrative too"),
    dict(id="p100-fold", file="wp/settings/data/settings_schema.json", old='"screen_narrative_folded"', new='"screen_narrative_folde"', suites=L, rule="a folded heading is remembered"),
    dict(id="p100-keys", file="wp/ui/ns_parts.py", old="else -1)))]].setFocus()\n            return True\n        return False", new="else -1)))]].click()\n            return True\n        return False",
         suites=L, rule="the arrows of the keyboard spend no comfort"),
    dict(id="p100-strike", file="wp/model/status_kinds.py", old="NEUTRAL if strike or stance else", new="NEUTRAL if stance else", suites=T, rule="a switch of the damage is neutral"),
    dict(id="p100-old", file="wp/model/status_kinds.py", old="    if not said and src.startswith(CATALOG):", new="    if False:", suites=T, rule="an old hero gets the tone from the catalog"),
    dict(id="p100-air", file="wp/ui/ns_button.py", old="after + lk.size(KEEP_AIR)\n", new="after\n", suites=K, rule="A1: 5 px of air between a word and its arrow"),
    dict(id="p100-cell", file="wp/ui/ns_kit.py", old="room = self.width() - 2 * lk.size(KEEP_AIR", new="room = self.width() - 0 * lk.size(KEEP_AIR", suites=K, rule="A1: the words of a cell keep off its corners"),
    dict(id="p100-plate", file="wp/ui/ns_button.py", old="        return self.mood in MOODS and skins.now() is not None", new="        return False", suites=K, rule="Q712: a good status is green, a bad one red"),
]
