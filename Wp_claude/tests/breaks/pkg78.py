"""Break registry: package 78: weapon mastery (RULES/weapons.md), sharing of items by code (RULES/gear.md "Item codes /
sharing"), the characters window, licenses and authors."""
B = ("model/test_pkg78b.py",)
C = ("model/test_pkg78c.py",)
D = ("ui/test_p78d.py",)
E = ("ui/test_p78e.py",)
MC, CO, MD, SH = "wp/commands/mastery_cmds.py", "wp/core/weapons.py", "wp/model/mastery.py", "wp/app/sharing.py"
CH, ST = "wp/app/characters.py", "wp/catalog/store.py"

ENTRIES = [
    # ------------------------------------------------------------ B: mastery
    dict(id="p78-penalty", file=CO, old="return QUALIFIED if int(weapon_level) >= int(required_level) else NOT_QUALIFIED_PENALTY",
         new="return QUALIFIED", suites=B, rule="B: below the required level = -4"),
    dict(id="p78-auto-way", file=MD, old='max(out, key=lambda w: (not unskilled(ch, of[w], it), level(ch, of[w])))', new='out[0]',
         suites=B, rule="B: the way with the highest level is used"),
    dict(id="p78-named-way", file=MD, old="        out += (named_id(it.iid),)\n", new="        pass\n", suites=B,
         rule="B: a named weapon is one more way"),
    dict(id="p78-picks-editor", file=MC, old="return n is not None and any(str(p.slot) == str(params.get(\"slot\", 0)) for p in n.picks)",
         new="return False", suites=B, rule="B: a filled bonus slot changes in the editor mode only"),
    dict(id="p78-picks-rule", file=MC, old='        wpn.validate_picks(mst.level(ch, wid), mst.with_taken(ch, wid, others) if bonus else others)\n',
         new='        pass\n', suites=B, rule="B: the bonus picks are checked"),
    dict(id="p78-picks-kept", file=MC, old='picks=_kept(new, e.weapon.name)',
         new='picks=mst.node(new, e.weapon.name).picks', suites=B, rule="B: a lower level drops the picks it does not open"),
    dict(id="p78-parents", file=MC, old="        ch = _add_parents(ch, parents)\n        try:\n            node = mst.node_from_entry(entry)\n",
         new="        try:\n            node = mst.node_from_entry(entry)\n", suites=B, rule="B: the parents of a new group come with it"),
    dict(id="p78-remind", file="wp/commands/training_cmds.py",
         old="    info = {\"cost\": cost, \"name\": name}\n    if len(mst.slots(mst.level(new, wid))) > len(mst.slots(mst.level(ch, wid))):",
         new="    info = {\"cost\": cost, \"name\": name}\n    if False:", suites=B, rule="B: a new bonus slot is reminded"),
    # ------------------------------------------------------------ C: sharing by code
    dict(id="p78-linked-travel", file=SH, old="            out.append({\"kind\": target, \"entry\": child})\n",
         new="            pass\n", suites=C, rule="C: the own entries the item names travel with it"),
    dict(id="p78-linked-shipped", file=SH, old="named = (plain(found) if found is not None and layer != cs.SHIPPED else None), ref",
         new="named = (plain(found) if found is not None else None), ref", suites=C, rule="C: shipped entries do not travel"),
    dict(id="p78-linked-reuse", file=SH, old="        add(x[\"kind\"], x[\"entry\"], reuse=True)", new="        add(x[\"kind\"], x[\"entry\"], reuse=False)",
         suites=C, rule="C: an identical own linked entry is reused"),
    dict(id="p78-links-rewritten", file=SH, old="        fields = rewrite(k, fields, named)\n", new="", suites=C,
         rule="C: the links are rewritten to the new ids"),
    dict(id="p78-check", file=SH, old="        check(session, k, fields)\n", new="", suites=C,
         rule="C: every entry of a code is checked against its schema"),
    dict(id="p78-formula", file=SH, old="                cf.validate(text)\n", new="                pass\n", suites=C,
         rule="C: a formula of a code goes through the validation"),
    dict(id="p78-cut", file=ST, old="        if not z.eof:\n", new="        if False:\n", suites=C, rule="C: a cut code is refused"),
    dict(id="p78-linked-limit", file=ST, old="len(linked) > limits.get(\"code_max_linked\"):", new="False:", suites=C,
         rule="C: the number of linked entries is limited"),
    dict(id="p78-brought", file="wp/commands/catalog_take_cmds.py", old="        return _brought(new, statuses)\n",
         new="        return new\n", suites=C, rule="C: the status an item names comes to the sheet with it"),
    # ------------------------------------------------------------ D: the characters window
    dict(id="p78-follow-name", file=CH, old="    _follow_name(session, name, new_name)\n    return new_name\n\n\ndef copy(",
         new="    return new_name\n\n\ndef copy(", suites=D, rule="D: the name inside follows the file name"),
    dict(id="p78-restore-backup", file=CH, old="    _backup(session, name)\n    try:\n", new="    try:\n", suites=D,
         rule="D: the present file is backed up before a return"),
    dict(id="p78-delete-trash", file=CH, old="    return session.delete(name)\n", new="    return None\n", suites=D,
         rule="D: delete moves the character to the trash"),
    dict(id="p78-delete-open", file="wp/ui/characters_dialog.py", old="            self._open_another()\n", new="            pass\n",
         suites=D, rule="D: after the open one is deleted another one opens"),
    dict(id="p78-rename-last", file="wp/ui/characters_dialog.py", old="            self.win.set_setting(\"last_character\", new)\n",
         new="            pass\n", suites=D, rule="D: a rename of the open one updates last_character"),
    # ------------------------------------------------------------ E: licenses and authors
    dict(id="p78-authors-file", file="wp/app/about.py", old="            \"authors\": tuple(str(x) for x in lines) if isinstance(lines, list) else (),\n",
         new="            \"authors\": (),\n", suites=E, rule="E: the authors are read from authors.json"),
    dict(id="p78-license-texts", file="wp/ui/about_dialog.py", old="            box.setPlainText(text or tr(\"about.no_text\"))\n",
         new="            box.setPlainText(tr(\"about.no_text\"))\n", suites=E, rule="E: the tabs show the license texts"),
]
