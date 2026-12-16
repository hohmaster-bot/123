"""Break registry: package 61 (the owner answers 2026-12-10: comfort max 10, spirit max (level + Cha mod) x 5, the
heavy load armor penalty with the dodge cap and the -10 ft from the light threshold, ability damage / drain lowering
the balance, the rule document links of the tabs)."""
A = ("model/test_pkg61a.py",)
B = ("model/test_pkg61b.py",)
C = ("model/test_pkg61c.py",)
U = ("ui/test_p61.py",)

ENTRIES = [
    # P1: comfort max 10, spirit (level + Cha mod) x 5
    dict(id="p61-comfort-level", file="wp/core/training.py",
         old="    return COMFORT_MAX + int(bonus)", new="    return COMFORT_MAX + 5 + int(bonus)",
         suites=A, rule="resources.md (owner 2026-12-10): comfort max 10 at every level"),
    dict(id="p61-comfort-bonus", file="wp/core/training.py",
         old="    return COMFORT_MAX + int(bonus)", new="    return COMFORT_MAX",
         suites=A, rule="resources.md: effects comfort_max still change the comfort max (+2 -> 12)"),
    dict(id="p61-spirit-level", file="wp/model/derived_view.py",
         old='    return max(0, SPIRIT_MULT * (int(ch.level) + ability_mod(ch, "cha")))',
         new='    return max(0, SPIRIT_MULT * (1 + ability_mod(ch, "cha")))',
         suites=A, rule="resources.md (owner 2026-12-10): spirit max = (LEVEL + Cha mod) x 5 (level 3, +2 -> 25)"),
    dict(id="p61-spirit-floor", file="wp/model/derived_view.py",
         old='    return max(0, SPIRIT_MULT * (int(ch.level) + ability_mod(ch, "cha")))',
         new='    return SPIRIT_MULT * (int(ch.level) + ability_mod(ch, "cha"))',
         suites=A, rule="resources.md: the spirit base is never below 0 before the bonuses (level 1, -2 -> 0)"),
    # P2: the heavy load
    dict(id="p61-heavy-from-light", file="wp/model/load_view.py",
         old="    return load_status(ch) != cdv.LOAD_LIGHT", new="    return load_status(ch) == cdv.LOAD_OVER",
         suites=B, rule="gear.md (owner 2026-12-10): the heavy load starts above the light threshold"),
    dict(id="p61-heavy-armor-penalty", file="wp/model/derived_view.py",   # moved in package 63 (skill_bonus)
         old="                         item_skill_penalty(ch)) + load_skill_penalty(ch, s)",
         new="                         item_skill_penalty(ch))",
         suites=B, rule="gear.md: the heavy load makes the armor check penalty worse by 2"),
    dict(id="p61-heavy-speed", file="wp/model/body_view.py",
         old="dvw.heavy_load(ch), armor_slowdown(ch))", new="dvw.overloaded(ch), armor_slowdown(ch))",
         suites=B, rule="gear.md: the heavy load gives speed -10 ft"),
    dict(id="p61-heavy-dodge", file="wp/model/derived_view.py",
         old="overloaded=heavy_load(ch), shield_enabled", new="overloaded=overloaded(ch), shield_enabled",
         suites=B, rule="gear.md: the heavy load caps Dex + dodge at +2"),
    dict(id="p61-heavy-skill-row", file="wp/model/skill_sources.py",
         old='        rows.append(src.rule_row("heavy_load", load, "gear.md"))', new="        pass",   # moved in package 63
         suites=B, rule="Sources of a skill name the heavy load part of the armor penalty"),
    dict(id="p61-heavy-speed-row", file="wp/model/sources.py",
         old='        rows.append(rule_row("heavy_load", int(cdv.OVERLOAD_SPEED_FT), "gear.md"))', new="        pass",
         suites=B, rule="Sources of the speed name the heavy load -10 ft"),
    dict(id="p61-heavy-ac-row", file="wp/model/sources.py",
         old='        rows.append(rule_row("heavy_load", load_cap, "gear.md"))', new="        pass",
         suites=B, rule="Sources of an AC cell name the heavy load cap of Dex + dodge"),
    # P3: ability damage / drain lowers the balance
    dict(id="p61-damage-x2", file="wp/rules_data/constants.json",
         old='"id": "balance.per_ability_damage", "value": 2,', new='"id": "balance.per_ability_damage", "value": 1,',
         suites=C, rule="stats.md (owner 2026-12-10): ability damage lowers the balance by 2 x the points"),
    dict(id="p61-drain-x3", file="wp/commands/edit_cmds.py",
         old="max(0, ab.permanent - old.permanent))", new="max(0, ab.damage - old.damage))",
         suites=C, rule="stats.md: the ability drain (permanent) lowers the balance by 3 x the points"),
    dict(id="p61-balance-floor", file="wp/commands/edit_cmds.py",    # moved in package 63 (the balance hit)
         old="        new = ability_hit_balance(new, lost, info)",
         new="        new = replace(new, balance_current=new.balance_current - lost)",
         suites=C, rule="stats.md (Q440): the balance floors at 0"),
    dict(id="p61-restore-free", file="wp/commands/edit_cmds.py",
         old="* max(0, ab.damage - old.damage)", new="* abs(ab.damage - old.damage)",
         suites=C, rule="stats.md: restoring ability damage gives no balance back and costs none"),
    dict(id="p61-form-fields", file="wp/app/data/forms.json",
         old='"ability:base", "ability:damage", "ability:permanent", "level",', new='"ability:base", "level",',
         suites=C, rule="the window path: the sheet editor has the damage and drain fields of every stat"),
    # P4: the rule document links
    dict(id="p61-links-tab", file="wp/ui/tab_pages.py",
         old="        self.rule_buttons = rlu.add_buttons(side, self.TAB)", new="        self.rule_buttons = []",
         suites=U, rule="the Injuries and Inventory tabs show the owner's rule document buttons"),
    dict(id="p61-links-combat", file="wp/ui/combat_tab.py",
         old="        self.rule_buttons = rlu.add_buttons(top, COMBAT)", new="        self.rule_buttons = []",
         suites=U, rule="the combat tab shows the owner's combat rule document button"),
    dict(id="p61-links-scheme", file="wp/app/rule_links.py",
         old="not url.lower().startswith(SCHEMES)", new="not url",
         suites=U, rule="a link that is not a web address is skipped"),
    dict(id="p61-links-click", file="wp/ui/rule_links_ui.py",
         old="lambda _=False, u=link.url: open_url(u)", new="lambda _=False, u=link.title: open_url(u)",
         suites=U, rule="a click opens exactly the address of the link"),
]
