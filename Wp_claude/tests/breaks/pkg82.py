"""Break registry: package 82 (the creation window: the draft, "Create", the preview, the kept drafts)."""
PA = ("core/test_p82_creation.py",)
PU = ("ui/test_p82_ui.py",)

ENTRIES = [
    dict(id="p82-ability-price", file="wp/commands/training_cmds.py",
         old="tr.ability_step_cost(a.base, asrc.race_part(ch, name))", new="tr.ability_step_cost(a.base, a.race)",
         suites=PA, rule="training.md: the price of +1 counts the whole race bonus (race field and race abilities)"),
    dict(id="p82-taken-away", file="wp/app/creation.py",
         old='    draft["steps"] = [s for s in draft["steps"] if s["key"] != key]\n',
         new='    draft["steps"] = list(draft["steps"])\n', suites=PA,
         rule="A2: a purchase taken away leaves the list, its training is free again"),
    dict(id="p82-burn", file="wp/commands/creation_cmds.py", old="    new = replace(ch, training=0, log=(), log_seq=0)\n",
         new="    new = replace(ch, log=(), log_seq=0)\n", suites=PU, rule="E2/E3: the training left burns at Create"),
    dict(id="p82-preview-settings", file="wp/app/creation_preview.py",
         old='    session = Session(os.path.join(base, "characters"), user, real.clock)\n',
         new='    session = Session(os.path.join(base, "characters"), real.user_dir, real.clock)\n', suites=PU,
         rule="C2: the preview works on a copy: nothing kept comes from it"),
    dict(id="p82-preview-gone", file="wp/ui/creation_preview.py", old="        cp_app.remove(self.creation.main.session)\n",
         new="        pass\n", suites=PU, rule="C2: the copy is deleted on leaving the preview"),
    dict(id="p82-draft-not-listed", file="wp/app/creation_drafts.py",
         old="    return os.path.join(session.characters_dir, FOLDER)\n", new="    return session.characters_dir\n",
         suites=PU, rule="D1: a draft never shows in the list of characters"),
    dict(id="p82-untouched", file="wp/app/creation_drafts.py",
         old='    return same and draft["training"] == per["training"] and draft["money"] == per["money"]\n',
         new="    return False\n", suites=PU, rule="D1: a window closed untouched keeps nothing"),
    dict(id="p82-name-taken", file="wp/ui/creation_finish.py",
         old="if n.casefold() == name.casefold()]", new="if n == name]", suites=PU,
         rule="E1: a name that exists stops Create (Windows: whatever the case)"),
]
