"""Break registry: package 47 (P1 the tower +0 / +4 / +6: p45-vol-tower and p46-tower-number; P2 the rule sets
Classic / Godbound / Ranniag, the catalog tab Mechanics; P3 the owner's character Clementine: later entries)."""
M1 = ("model/test_pkg47a.py",)
UI1 = ("ui/test_p47.py",)
RS = "wp/model/rule_set.py"
MC = "wp/commands/mechanics_cmds.py"
MD = "wp/catalog/data/mechanics.json"

ENTRIES = [
    # ------------------------------------------------------------ P2 the rule set itself
    dict(id="p47-default-classic", file=RS, old='    mid: str = CLASSIC                 # the catalog entry id',
         new='    mid: str = "ranniag"               # the catalog entry id', suites=M1,
         rule="owner: Klassik is the default for new and old characters"),
    dict(id="p47-switch-read", file=RS, old='    return got[-1] if got else switches.SWITCHES[sid]["default"]\n',
         new='    return switches.SWITCHES[sid]["default"]\n', suites=M1 + UI1,
         rule="the rule sets are data: the switches of the active entry are read"),
    dict(id="p47-editor-gate", file="wp/app/session.py",
         old="                                     or mechanics_cmds.needs_editor(self.character, command, params)):\n",
         new="                                     or False):\n", suites=M1 + UI1,
         rule="owner: switching later: editor mode only"),
    dict(id="p47-warning", file=MC, old='        return {"warnings": (RULES_CHANGE,)}\n', new="        return {}\n", suites=M1,
         rule="owner: switching later warns 'pravila izmenjatsja'"),
    # ------------------------------------------------------------ Godbound
    dict(id="p47-gb-slots", file=MC, old="    if rs.slots_forbidden(ch):\n        raise CommandError(\"the rule set %s forbids",
         new="    if False:\n        raise CommandError(\"the rule set %s forbids", suites=M1,
         rule="owner Godbaund: 'zapreshchaet brat' sloty v klassy' (a slot purchase is refused)"),
    dict(id="p47-gb-data-slots", file=MD, old='"target": "switch:slots",\n     "value": 0,\n     "note": "forbidden"',
         new='"target": "switch:slots",\n     "value": 0,\n     "note": "allowed"', suites=M1,
         rule="Godbound forbids slots (data)"),
    dict(id="p47-gb-caster", file=RS, old="    if base == mg.SLOTS and value(ch, \"slot_casting\") == \"mana\":\n        return mg.MAGE\n",
         new="    if False:\n        return mg.MAGE\n", suites=M1,
         rule="owner Godbound: slot casters use mana and cast by the mage rules"),
    dict(id="p47-gb-hidden", file="wp/model/sheet_numbers.py",
         old="    return {} if rule_set.slots_forbidden(ch) else {c: slot_pool(ch, c) for c in ch.slots}\n",
         new="    return {c: ch.slots[c] for c in ch.slots}\n", suites=M1,
         rule="Godbound: the slots are not shown (the rule set decides what is shown)"),
    dict(id="p47-slots-keep", file="wp/model/bridge.py", old="    out = dict(ch.slots)\n", new="    out = {}\n",
         suites=M1, rule="owner: the stored slots are kept while hidden (back to Klassik exactly as they were)"),
    # ------------------------------------------------------------ Ranniag
    dict(id="p47-rn-brand-name", file=RS, old="    if brand and not brand_line(ch):\n", new="    if False:\n",
         suites=M1, rule="owner: in other rule sets the brand is written after the name [brand]"),
    dict(id="p47-rn-brand-form", file="wp/app/forms.py",
         old="        if not rule_set.brand_line(session.character):\n", new="        if True:\n", suites=M1,
         rule="owner Ranniag: the brand is a separate editable line of the item form"),
    dict(id="p47-rn-base", file=MD, old='"target": "base_slots",\n     "value": 3', new='"target": "base_slots",\n     "value": 2',
         suites=M1, rule="owner Ranniag: 'Bazovaja baza rastet na 3'"),
    dict(id="p47-rn-mission-hp", file=MC, old="        it = itm.with_hp(it, max(0, itm.hp_current(it, dv.picks(ch, it)) - hp))\n",
         new="        it = itm.with_hp(it, itm.hp_current(it, dv.picks(ch, it)) - hp)\n", suites=M1,
         rule="end of mission: 1 HP lost, min 0"),
    dict(id="p47-rn-mission-base", file=MC, old="    worn = [it.iid for it in ch.items if not itm.at_base(it) and not it.destroyed]\n",
         new="    worn = [it.iid for it in ch.items if not it.destroyed]\n", suites=M1,
         rule="end of mission: only what is ON the character (not at the base)"),
    dict(id="p47-rn-mission-charges", file=MC,
         old="        return replace(it, usage=replace(it.usage, charges_current=max(0, it.usage.charges_current - n)))\n",
         new="        return it\n", suites=M1, rule="end of mission: a charged item loses 1 charge"),
    dict(id="p47-rn-mission-consumable", file=MC, old="        return replace(it, quantity=max(0, it.quantity - n))\n",
         new="        return it\n", suites=M1, rule="end of mission: a consumable loses 1"),
    dict(id="p47-rn-energy-combat", file=MC, old="    return replace(ch, energy_lost=ch.energy_lost + before.balance_cap_hits)\n",
         new="    return ch\n", suites=M1, rule="owner Ranniag exhaustion: it does NOT regenerate after combat"),
    dict(id="p47-rn-energy-max", file="wp/model/derived_view.py", old="               - rule_set.energy_lost(ch))\n",
         new="               - 0)\n", suites=M1, rule="Ranniag: the lost energy lowers the balance max"),
    dict(id="p47-rn-energy-rest", file=MC,
         old='    return replace(ch, energy_lost=max(0, ch.energy_lost - int(rd.const("mechanics.energy_short_rest", ch))))\n',
         new="    return ch\n", suites=M1, rule="owner Ranniag: a short rest gives +1"),
    dict(id="p47-rn-energy-bp", file=MC, old="    return commit(replace(ch, energy_lost=0, bp_current=ch.bp_current - cost),",
         new="    return commit(replace(ch, energy_lost=0, bp_current=ch.bp_current),", suites=M1,
         rule="owner Ranniag: 1 BP restores the energy to max"),
    # ------------------------------------------------------------ the window
    dict(id="p47-ui-energy-label", file="wp/ui/resources_block.py",
         old='                row.label.setText(tr("resource.energy"))\n', new="                pass\n", suites=UI1,
         rule="owner Ranniag: the balance max is shown as 'energija'"),
    dict(id="p47-ui-mission", file="wp/ui/combat_tab.py",
         old='        self.buttons["mission"].setVisible(bool(c.get("mechanics", {}).get("wear")))\n',
         new='        self.buttons["mission"].setVisible(False)\n', suites=UI1, rule="Ranniag: the end of mission action"),
    dict(id="p47-ui-ask", file="wp/ui/tab_catalogs.py",
         old="            if ui_data.rules_change(self.session, cmd, p):     # package 47", new="            if False:     # package 47",
         suites=UI1, rule="owner: switching later warns first ('pravila izmenjatsja')"),
]
M3 = ("model/test_pkg47b.py",)
ENTRIES += [
    # ------------------------------------------------------------ P3 Clementine: the sheet numbers come from the rules
    dict(id="p47-cl-balance", file="wp/catalog/data/race_abilities/ranniag.json",
         old='"target": "load_mod",\n     "value": 3\n    },\n    {\n     "target": "save:fort",',
         new='"target": "load_mod",\n     "value": 3\n    },\n    {\n     "target": "save:ref",', suites=M3,
         rule="Clementine sheet: Fort +2 (the Ragmal racial +2)"),
    dict(id="p47-cl-regen", file="wp/catalog/data/race_abilities/ranniag.json",
         old='"target": "natural_regen_percent",\n     "value": 100', new='"target": "natural_regen_percent",\n     "value": 0',
         suites=M3, rule="Clementine sheet: HP per 1 BP +6 (2 + level, doubled by Ragmal)"),
    dict(id="p47-cl-familiar", file="wp/catalog/data/class_abilities/core.json",
         old='"option": "volsh_familiar",\n   "effects": [\n    {\n     "target": "spell_price_discount",\n     "value": "2 * level",',
         new='"option": "volsh_familiar",\n   "effects": [\n    {\n     "target": "spell_price_discount",\n     "value": "level",', suites=M3,
         rule="Clementine table: circle 0 x7 = 56, circle 1 x13 = 169 (the familiar discount 2 x level)"),
]
