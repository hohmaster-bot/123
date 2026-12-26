"""Break registry: package 48 (P1 the class data fixes: the familiar skill effect, the Ranniag long rest, the
self-review fixes; P3 the summons core: later entries)."""
M1 = ("model/test_pkg48a.py",)
CL = ("model/test_pkg47b.py",)
AC = "wp/model/ability_choice.py"
CA = "wp/catalog/data/class_abilities/core.json"

ENTRIES = [
    # ------------------------------------------------------------ P1 the familiar competence (Q354 was a bug)
    dict(id="p48-choice-apply", file=AC,
         old='            out.append(replace(e, target=e.target.replace(PLACEHOLDER, f.choice)))\n',
         new='            out.append(e)\n', suites=M1 + CL,
         rule="owner: the familiar +3 is an effect on the chosen skill (Klementin Kulinarija +9)"),
    dict(id="p48-choice-feat", file="wp/model/derived_view.py",
         old="                 for e in ach.effects(f))\n", new="                 for e in f.effects)\n", suites=M1 + CL,
         rule="the feat bonuses read the effects with the chosen target"),
    dict(id="p48-choice-warn", file="wp/model/class_view.py",
         old='    out += [("choice_needed", fid, kind) for fid, kind in ach.missing(ch)]\n', new="", suites=M1,
         rule="the class view warns while the choice is empty"),
    dict(id="p48-choice-check", file="wp/commands/class_cmds.py",
         old='    if value and feat.choice_kind == "skill" and not any(s.name == value for s in ch.skills):\n',
         new="    if False:\n", suites=M1, rule="the pick must be a skill of the character"),
    dict(id="p48-choice-data", file=CA, old='"choice": "skill",\n   "effects": [\n    {\n     "target": "skill:@choice",\n     "value": "3 + level / 3",',
         new='"choice": "skill",\n   "effects": [\n    {\n     "target": "skill:@choice",\n     "value": "3",', suites=M1,
         rule="owner: +3, grows by +1 at every 3rd level"),
    dict(id="p48-choice-take", file="wp/model/races.py", old='choice_kind=str(a.get("choice", "")), choice_own',
         new='choice_own', suites=M1 + CL, rule="the ability keeps what it asks the player to choose"),
    # ------------------------------------------------------------ P1 Ranniag long rest (Q351)
    dict(id="p48-long-energy", file="wp/commands/mechanics_cmds.py",
         old="    return replace(ch, energy_lost=0)\n", new="    return ch\n", suites=M1 + ("model/test_pkg47a.py",),
         rule="owner Q351: 'Dlinnyj polnost'yu regenit vse': the long rest restores the energy"),
    dict(id="p48-long-energy-classic", file="wp/commands/mechanics_cmds.py",
         old='    energy fully (nothing stays lost)."""\n    if not rs.energy(ch):\n',
         new='    energy fully (nothing stays lost)."""\n    if False:\n', suites=M1,
         rule="outside Ranniag the stored lost energy is not touched (nothing converted)"),
    # ------------------------------------------------------------ P1 self-review fixes
    dict(id="p48-sr-gold", file="wp/catalog/data/items.json", old='     "charges": 1,\n     "recharge": "manual"',
         new='     "charges": 2,\n     "recharge": "manual"', suites=M1,
         rule="owner: Zolotaya magiya rerolls one roll a session"),
    dict(id="p48-sr-ward", file=CA, old='     "value": "1 + level / 5",\n     "situational"',
         new='     "value": "1 + level / 4",\n     "situational"', suites=M1,
         rule="owner: Zashchita ot shkoly +1, +1 at every 5th level (situational)"),
    dict(id="p48-sr-learn", file=CA, old='     "value": -5,\n     "situational": "',
         new='     "value": -4,\n     "situational": "', suites=M1,
         rule="owner: Izuchenie magii, prodvinutoe: -5 to Iskusstvo magii for that check"),
]

M2 = ("model/test_pkg48b.py",)
SM = "wp/model/summons.py"
SC = "wp/commands/summon_cmds.py"

ENTRIES += [
    # ------------------------------------------------------------ P3 the summons core (RULES/summons.md)
    dict(id="p48-sum-formula", file="wp/model/creature_live.py", old='            return self.owner.get(key, default)',
         new='            return 1', suites=M2,
         rule="owner: template numbers may be a formula of the owner's level / lvl"),
    dict(id="p48-sum-formula-check", file=SC, old="        if not sm.valid(t):\n", new="        if False:\n",
         suites=M2, rule="a card number is a number or a formula of the level"),
    dict(id="p48-sum-hp-start", file=SC, old='replace(cr, hp_current=sm.hp_max(ch, cr), balance_current',
         new='replace(cr, hp_current=0, balance_current', suites=M2,
         rule="a new card starts with its HP max"),
    dict(id="p48-sum-down", file=SM, old='cr.hp_current <= 0 and', new='cr.hp_current < 0 and',
         suites=M2, rule="owner: at HP 0 the creature is highlighted red"),
    dict(id="p48-sum-heal-cap", file=SC, old="max(cr.hp_current, min(top, cr.hp_current + n))",
         new="max(cr.hp_current, cr.hp_current + n)", suites=M2, rule="a heal stops at the HP max"),
    dict(id="p48-sum-edit-hp", file=SC, old='n not in ("rounds_left", "cid")',
         new='n not in ("rounds_left", "cid", "hp_current")', suites=M2,
         rule="editing a card keeps its current HP"),
    dict(id="p48-sum-cell", file='wp/model/creature_ac.py', old='value(ctx, cr.ac_cells[c]) if c in cr.ac_cells else None',
         new='None', suites=("model/test_p91_ac.py", "model/test_p89a_play.py"), rule="owner: AC by side (the AC cells)"),
    dict(id="p48-sum-barding", file=SM, old="            if it.equipped or it.in_hands:\n", new="            if False:\n",
         suites=M2, rule="owner: barding gives AC through sources"),
    dict(id="p48-sum-bab", file=SM, old="        if a.from_bab and bab is not None:\n", new="        if False:\n",
         suites=M2, rule="owner: companion attack numbers from BAB"),
    dict(id="p48-sum-tick-dec", file=SM, old='c.rounds_left - (0 if held else 1)', new='c.rounds_left',
         suites=M2, rule="owner: a creature with rounds ticks at zero initiative"),
    dict(id="p48-sum-tick-inactive", file=SM, old="                c = replace(c, rounds_left=0, active=False)\n",
         new="                c = replace(c, rounds_left=0)\n", suites=M2,
         rule="owner: when its term ends the creature becomes INACTIVE"),
    dict(id="p48-sum-tick-note", file=SM, old="SOURCE + c.cid, ENDED,", new='SOURCE + c.cid, "other",', suites=M2,
         rule="owner: at the end of its term a reminder appears"),
    dict(id="p48-sum-tick-hook", file="wp/commands/combat_cmds.py", old="    new, ended = summons.tick(new)",
         new="    ended = ()", suites=M2, rule="the summons tick together with the statuses (the tick command)"),
    dict(id="p48-sum-rows", file=SM, old='if (c.active or c.rounds) and', new='if c.active and',
         suites=M2, rule="owner: an ended creature stays shown (inactive), nothing is deleted"),
    dict(id="p48-sum-reactivate", file=SC,
         old="    left = cr.rounds if on and cr.rounds and cr.rounds_left <= 0 else cr.rounds_left\n",
         new="    left = cr.rounds_left\n", suites=M2, rule="switched on again: the full lifetime (Q362)"),
    dict(id="p48-sum-editor", file="wp/app/session.py", old="                                     + summon_cmds.EDITOR_ONLY",
         new="                                     + ()", suites=M2,
         rule="owner: remove_creature is gated by the editor mode like other removals"),
    dict(id="p48-sum-catalog-add", file="wp/commands/catalog_take_cmds.py", old='    if kind == "summon_templates":',
         new='    if False:', suites=M2, rule="owner: a template is called with the Prizvat' button (catalog Add)"),
    dict(id="p48-sum-template", file=SM, old='"origin": cr.origin, "hp_max": cr.hp_max,',
         new='"origin": cr.origin, "hp_max": "0",', suites=M2, rule="owner: a saved card is a TEMPLATE"),
]
