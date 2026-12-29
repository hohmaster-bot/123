"""Sources of every derived sheet number (package 34, owner: "every number has sources; the editor mode shows them
all and can change them"). One uniform view:

view(ch, number) -> {"number", "total", "rows": (row, ...), "target", "editable_target"}; a row is a dict
    id, name (an i18n key or a record name), kind (rule | stored | effect | manual), value, on, derived (computed from
    class / level / stats: shown with the rule that made it), manual (a SourceRow of the character), counted (whether
    the value is in the total: bonuses of one type do not stack), rule (the RULES file of a derived row).
The total is ALWAYS the real number of the sheet (the same function every other view uses), never stored; the rows
explain it: for every number the counted rows add up to the total (tests). Breakdowns that already exist are reused
(stats_view lines, screen_view.attack_number lines, screen_view.cell_lines); the "bonuses" line of them is opened up
into one row per effect source (statuses, feats, items, injuries, quirks, templates) and the manual rows.
Manual rows (Character.source_rows, commands source_add / source_edit / source_toggle / source_remove) are flat
effects on the number's effect target (source_row.TARGETS); a derived row is never written: the owner corrects it
with a manual row. Numbers: NUMBERS + "pool:<id>" + "ac:<cell>". No Qt here.
"""
from wp.core import bonuses as bo
from wp.core import effects as ef
from wp.model import blocks as blk
from wp.model import derived_view as dv
from wp.model import source_row as sr
from wp.rules_data import rules as rd

RULE, STORED, EFFECT, MANUAL = "rule", "stored", "effect", "manual"
NUMBERS = ("hp_max", "balance_max", "spirit_max", "mana_max", "temp_hp", "attack_melee", "attack_ranged",
           "initiative", "cmb", "cmd", "fort", "ref", "will", "speed", "load", "attention", "ot", "pain", "morale",
           "fast_healing", "regeneration",      # package 55
           "base_slots", "comfort_max")         # package 59 (GP31, GP28): the base slots, the comfort maximum
SAVES = ("fort", "ref", "will")
MANUAL_PREFIX = "source:"
STATUS = "status:"                     # package 34 part 2: the effects of one buff / status (read-only)


def known(ch, number):
    if sr.weapon_of(number) is not None:             # package 94
        return any(sr.weapon_of(number) in (a.item, a.group) for a in ch.attacks)
    if number in NUMBERS:
        return True
    if number.startswith(sr.POOL):
        return any(p.pid == number[len(sr.POOL):] for p in ch.pools)
    if number.startswith(sr.AC):
        from wp.core import ac_zones as acz
        return number[len(sr.AC):] in acz.CELLS
    if number.startswith(STATUS):
        return any(s.sid == number[len(STATUS):] for s in ch.statuses)
    from wp.model import skill_sources
    if number.startswith(skill_sources.PREFIX):      # package 58 (GP24): the bonus of one skill
        return skill_sources.known(ch, number)
    from wp.model import ability_sources
    if number.startswith(ability_sources.PREFIX):    # package 62: one ability score
        return ability_sources.known(ch, number)
    from wp.model import sheet_sources
    if number.startswith(sheet_sources.PREFIX):      # package 66: the numbers of the read-only character sheet
        return sheet_sources.known(ch, number)
    return number.startswith(sr.CONST)      # package 37: any name (an unknown one gives a warning, never a raise)


def _row(rid, name, kind, value, on=True, derived=False, manual=False, counted=True, rule="", record="", via=()):
    """record (package 59, GP43): the kind of record behind the row (source_names.KINDS; "" = a rule / formula row);
    via: the records that changed a formula row (GP42: the Finesse feat on CMB with Dex)."""
    return {"id": rid, "name": name, "kind": kind, "value": int(value), "on": bool(on), "derived": bool(derived),
            "manual": bool(manual), "counted": bool(counted and on), "rule": rule, "record": record,
            "via": tuple(via)}


def rule_row(rid, value, rule):
    return _row(rid, "source." + rid, RULE, value, derived=True, rule=rule)


def stored_row(rid, value):
    return _row(rid, "source." + rid, STORED, value)


# ------------------------------------------------------------------ effect rows (one per source, with stacking)
def source_name(ch, src):
    """The record name (package 59: by id or by name, source_names.record); a rule source as the i18n key
    source.<id> (morale, pain ...)."""
    from wp.model import source_names as sn
    return sn.name_of(ch, src) or "source." + (src or "unknown")


def _record_kind(ch, src):
    from wp.model import source_names as sn
    got = sn.record(ch, src)
    return got[1] if got else ""


def _counted(bonuses):
    """Which bonuses count (bonuses.stack): adding types all; per other type the winner (larger bonus vs larger
    penalty; equal -> none)."""
    flags = [b.btype in bo.ADDING_TYPES for b in bonuses]
    for t in {b.btype for b in bonuses if b.btype not in bo.ADDING_TYPES}:
        idx = [i for i, b in enumerate(bonuses) if b.btype == t]
        pos = max(idx, key=lambda i: int(bonuses[i].value), default=None)
        neg = min(idx, key=lambda i: int(bonuses[i].value), default=None)
        best = max(0, int(bonuses[pos].value))
        worst = min(0, int(bonuses[neg].value))
        win = bo.winner(best, worst)
        if win and win == best:
            flags[pos] = True
        elif win:
            flags[neg] = True
    return flags


def effect_rows(ch, bonuses):
    """Rows of a stacked bonus list: manual rows by their SourceRow, others by their record name."""
    bonuses = list(bonuses)
    flags = _counted(bonuses)
    rows = []
    manual = {r.sid: r for r in ch.source_rows}
    for b, on in zip(bonuses, flags):
        if b.source.startswith(MANUAL_PREFIX) and b.source[len(MANUAL_PREFIX):] in manual:
            r = manual[b.source[len(MANUAL_PREFIX):]]
            rows.append(_row(r.sid, r.name, MANUAL, b.value, manual=True, counted=on, record="manual"))
        else:
            rows.append(_row(b.source or b.btype, source_name(ch, b.source), EFFECT, b.value, counted=on,
                             record=_record_kind(ch, b.source)))
    return rows


def off_rows(ch, number):
    """Manual rows switched off (they give no effect, so they are not among the bonuses)."""
    return [_row(r.sid, r.name, MANUAL, r.value, on=False, manual=True, record="manual") for r in ch.source_rows
            if r.number == number and not r.on and not r.when]


def when_rows(ch, number):
    """Package 94 B.10: the manual rows with a condition ("against paralysis"): never in the total, changed in the card."""
    return tuple(r for r in ch.source_rows if r.number == number and r.when)


def target_bonuses(ch, target):
    """The bonuses of a sheet_targets.value target (same filter as sheet_targets.stack_of)."""
    from wp.model import sheet_targets as stg
    if not stg._has(ch, target):
        return []
    bs = [b for b in stg.sheet_bonuses(ch) if b.target == target and b.btype not in bo.AC_ONLY_TYPES and not b.cells]
    return blk.unblocked(ch, bs, target)


def typed_bonuses(ch, target, extra=None):
    """The bonuses of stats_view._typed (rolls and saves: morale and pain included where they apply)."""
    bs = [b for b in dv.all_bonuses(ch)
          if bo.applies(b, target) or (extra is not None and b.target == extra and b.btype not in bo.AC_ONLY_TYPES)]
    return blk.unblocked(ch, bs, target, extra)


def _target_rows(ch, number, target):
    return effect_rows(ch, target_bonuses(ch, target)) + off_rows(ch, number)


# ------------------------------------------------------------------ the numbers
def _hp(ch):
    con = dv.ability_mod(ch, "con")
    dice = sum(max(1, d + con) for d in dv.hit_dice(ch))
    rows = [rule_row("hit_dice", dice, "progression.md"), stored_row("hp_race", ch.hp_race),
            stored_row("hp_bonus", ch.hp_bonus)] + _target_rows(ch, "hp_max", "hp_max")
    return dv.hp_max(ch), rows


def _balance(ch):
    rows = [rule_row("armor", dv.armor_bonus(ch), "rest.md"), rule_row("bp_current", ch.bp_current, "rest.md"),
            stored_row("balance_bonus", ch.balance_bonus), rule_row("shield", dv.shield_balance_bonus(ch), "gear.md")]
    rows += _target_rows(ch, "balance_max", "balance_max")
    total = dv.balance_max(ch)
    if ch.in_combat:                   # the combat snapshot and the hits (resources.md)
        base = dv.balance_max_base(ch)
        rows.append(rule_row("combat_cap", total - base, "resources.md"))
    return total, rows


def _spirit(ch):
    rows = [rule_row("spirit_base", dv.spirit_base(ch), "resources.md")]
    rows += [_row("bonus:%d" % i, name, STORED, v) for i, (name, v) in enumerate(ch.spirit_bonuses)]
    rows += _target_rows(ch, "spirit_max", "spirit_max")
    total = dv.spirit_max(ch)
    return total, _floor(rows, total)


def class_row(ch, value):
    """Package 51 (owner Q380): a number of the class record, named by the class (e.g. "Volshebnik")."""
    from wp.model import classes as klass
    ci = klass.info(ch)
    return _row("class", (ci.name or ci.cid) if ci is not None else "source.class", RULE, value, derived=True,
                rule="classes.md", record="class")


def _mana(ch):
    from wp.model import classes as klass
    rows = [stored_row("mana_base", ch.mana.max)] + ([class_row(ch, klass.mana(ch))] if klass.info(ch) else []) +         _target_rows(ch, "mana_max", "mana_max")
    total = dv.mana_pool(ch).max
    return total, _floor(rows, total)


def _pool(ch, pid):
    from wp.model import formulas as fx
    from wp.model import pool_view as pv
    p = next(x for x in ch.pools if x.pid == pid)
    kind = RULE if isinstance(p.max, str) else STORED
    rows = [_row("pool_base", "source.pool_base", kind, fx.safe_value(p.max, ch), derived=kind == RULE,
                 rule=str(p.max) if kind == RULE else "")]
    rows += _target_rows(ch, sr.POOL + pid, sr.POOL_TARGET + pid)
    total = pv.max_of(ch, p)
    return total, _floor(rows, total)


def _temp(ch):
    """Own temp HP (owner, package 35, Q229 closed): the "by button" pool, the effects of target temp_hp (manual
    rows, own feats / items) and the part damage already used; the temp HP of statuses (external buffs) are no rows:
    view() gives them as "external" (shown in the statuses block). They do not add up: the largest counts, and the stacking ones
    (queue task 40)."""
    alone, adding = dv.temp_hp_own_left(ch)
    stack = {src for src, e in blk.active_effects(ch) if e.target == dv.TEMP_HP_TARGET and e.stacks}
    own = [r for r in _target_rows(ch, "temp_hp", dv.TEMP_HP_TARGET) if r["value"] or r["manual"]]
    rows = [stored_row("temp_button", ch.temp_hp)] + own
    most = max((r for r in own if r["on"] and r["id"] not in stack), key=lambda r: r["value"], default=None)
    for r in rows:
        r["counted"] = r["on"] and (r["id"] in stack or r is (rows[0] if ch.temp_hp >= alone else most))
    total = max(ch.temp_hp, alone) + adding
    spent = sum(r["value"] for r in rows if r["counted"]) - total
    return total, rows + ([stored_row("temp_spent", -spent)] if spent else [])


def _lines(ch, number, lines, bonuses, rule="combat.md"):
    """A breakdown (label, value) with its "bonuses" line opened up into effect rows."""
    from wp.model import classes as klass
    rows = []
    for label, value in lines:
        if label == "bonuses":
            rows += effect_rows(ch, bonuses) + off_rows(ch, number)
        elif klass.info(ch) is not None and (label == "bab" or (label == "base" and number in SAVES)):
            rows.append(class_row(ch, int(value)))      # package 51 (Q380): BAB / base save by the class
        else:
            row = rule_row(label.replace(":", "_"), int(value), rule)
            if label == "stat:dex" and number in FINESSE_NUMBERS:      # package 59 (GP42): the feat that chose Dex
                from wp.model import source_names as sn
                row["via"] = sn.finesse_feats(ch) if _by_finesse(ch, number) else ()
            if label == "shield":              # queue task 65: the feat that puts it into the CMD
                row["via"] = _givers(ch, "cmd_shield:")
            rows.append(row)
    return rows


def _givers(ch, head):
    """The names of what carries an effect with this head of its target."""
    return tuple(dict.fromkeys(source_name(ch, src) for src, e in blk.active_effects(ch) if e.target.startswith(head)))


FINESSE_NUMBERS = ("cmb", "attack_melee")


def _by_finesse(ch, number):
    """Dex stands there because of the Finesse flag (combat.md "has finesse"), not by a record's own choice."""
    from wp.catalog.feats_catalog import FINESSE, has_flag
    if not has_flag(ch, FINESSE):
        return False
    if number == "cmb":
        return True
    from wp.model import attack_view as av
    from wp.model import screen_view as scr
    src = scr.attack_source(ch, "melee")
    rec = next((r for r in ch.attacks if src == scr.RECORD + r.rid), None)
    item = next((it for it in ch.items if rec is not None and it.iid == rec.item), None)
    return rec is not None and not rec.stat and item is not None and bool(item.finesse) and \
        av.attack_stat(ch, item, rec) == "dex"


def _attack(ch, kind):
    from wp.model import screen_view as scr
    a = scr.attack_number(ch, kind)
    number = "attack_" + kind
    return a["total"], _lines(ch, number, a["lines"], target_bonuses(ch, number))


def _stat(ch, number):
    from wp.model import stats_view as stv
    if number in SAVES:
        s, bs = stv.save(ch, number), typed_bonuses(ch, bo.SAVE, bo.SAVE_PREFIX + number)
    else:
        s = {"initiative": stv.initiative, "cmb": stv.cmb, "cmd": stv.cmd}[number](ch)
        bs = typed_bonuses(ch, {"initiative": bo.INITIATIVE, "cmb": bo.CMB, "cmd": bo.CMD}[number])
    return s.total, _lines(ch, number, s.lines, bs, "progression.md" if number in SAVES else "combat.md")


def _speed(ch):
    from wp.model import body_view as bv
    rows = [stored_row("base_speed", ch.base_speed)] + effect_rows(ch, typed_bonuses(ch, bo.SPEED)) + \
        off_rows(ch, "speed")
    rows.append(rule_row("armor_slowdown", -bv.armor_slowdown(ch), "gear.md"))
    if dv.heavy_load(ch):              # package 61: the heavy load -10 ft is named (gear.md "Weight")
        from wp.core import derived as cdv
        rows.append(rule_row("heavy_load", int(cdv.OVERLOAD_SPEED_FT), "gear.md"))
    total = bv.speed(ch)
    over = total - sum(r["value"] for r in rows if r["counted"])
    if over:                           # the speed multiplier (rule switch)
        rows.append(rule_row("speed_other", over, "gear.md"))
    return total, rows


def _load(ch):
    rows = [rule_row("stat_str", dv.ability_mod(ch, "str"), "gear.md")] + _target_rows(ch, "load", "load_mod")
    return sum(r["value"] for r in rows if r["counted"]), rows


def _attention(ch):
    from wp.model.derived_view import ATTENTION_DRIVE_LEVEL, ATTENTION_LEVEL_STEP
    rows = [rule_row("attention_base", 1, "narrative.md"),
            rule_row("attention_level", dv.attention_level(ch) // ATTENTION_LEVEL_STEP, "narrative.md"),
            rule_row("attention_drives", sum(1 for d in ch.drives if d.level >= ATTENTION_DRIVE_LEVEL),
                     "narrative.md")]
    rows += _target_rows(ch, "attention", "attention_per_cycle")
    return dv.attention_per_cycle(ch), rows


def _ot(ch):
    """OT (trauma): a stored count (resources.md "OT"); no effect target: read-only (package 35, the bottom strip)."""
    return ch.trauma, [stored_row("ot_stored", ch.trauma)]


def _pain(ch):
    """Pain: every pain entry (resources.md "Pain") and the temporary pain from HP below 0; read-only."""
    from wp.core import pain as pn
    rows = [_row("pain:%d" % i, PAIN_SOURCES.get(e.source, e.source) or "source.pain_entry", STORED, e.amount)
            for i, e in enumerate(ch.pain)]
    rows.append(rule_row("pain_hp", pn.pain_from_hp(ch.hp_current), "resources.md"))
    return dv.pain_total(ch), rows


# package 59 (GP43): the pain entries the engine writes, by their i18n key (never the English text)
PAIN_SOURCES = {"balance overflow": "source.pain_overflow", "balance damage overflow": "source.pain_overflow",
                "tick: balance overflow": "source.pain_tick_overflow", "HP cost overflow": "source.pain_hp_cost",
                "spell: balance short": "source.pain_spell_balance",
                "ability damage overflow": "source.pain_ability"}


def _morale(ch):
    """The morale scale (defense.md): the stored scale + effects "morale_scale" (manual rows: that target)."""
    rows = [stored_row("morale_scale", ch.morale_scale)] + _target_rows(ch, "morale", "morale_scale")
    return sum(r["value"] for r in rows if r["counted"]), rows


def _ac(ch, cell):
    from wp.model import ac_zones_view as zv
    from wp.model import screen_view as scr
    total = zv.cells(ch)[cell]["full"]
    parts = scr.cell_lines(ch)[cell]
    load_cap = 0
    if dv.heavy_load(ch):              # package 61: the heavy load caps Dex + dodge; the cut is its own row
        from dataclasses import replace
        free = dict(scr.cell_lines(ch, replace(dv.ac_input(ch), overloaded=False))[cell])
        load_cap = int(dict(parts).get(bo.DODGE, 0)) - int(free.get(bo.DODGE, 0))
        parts = tuple((layer, free[layer] if layer == bo.DODGE else value) for layer, value in parts)
    manual = [r for r in ch.source_rows if r.number == sr.AC + cell and not r.when]
    on_sum = sum(int(r.value) for r in manual if r.on)
    rows = []
    for layer, value in parts:         # the manual rows are inside the flat layer: shown apart
        v = int(value) - (on_sum if layer == bo.FLAT else 0)
        focus = [r for r in _target_rows(ch, sr.AC + cell, "shield_bonus") if r["value"]] if layer == bo.SHIELD and v else []      # queue task 65
        if focus and sum(r["value"] for r in focus if r["counted"]) < v:
            rows += focus
            v -= sum(r["value"] for r in focus if r["counted"])
        if v or layer != bo.FLAT:
            rows.append(_row("layer_" + layer, "layer." + layer, RULE, v, derived=True, rule="defense_layers.md"))
    rows += [_row(r.sid, r.name, MANUAL, r.value, on=r.on, manual=True) for r in manual]
    if load_cap:
        rows.append(rule_row("heavy_load", load_cap, "gear.md"))
    rows = [rule_row("ac_base", rd.const("ac.base"), "defense.md")] + rows
    diff = total - sum(r["value"] for r in rows if r["counted"])
    if diff:                           # a rule the layers do not name (shown, so the rows add up)
        rows.append(rule_row("ac_other", diff, "defense_layers.md"))
    return total, rows


def _per_tick(ch, number):
    """Package 55: fast healing / regeneration (HP per zero-initiative tick): the effects aimed at the target."""
    from wp.model import sheet_targets as stg
    return stg.value(ch, number), _target_rows(ch, number, number)


def _floor(rows, total):
    """A floor of the rules (max(0, ...)) shown as its own row so the rows still add up."""
    diff = total - sum(r["value"] for r in rows if r["counted"])
    return rows + ([rule_row("floor", diff, "resources.md")] if diff else [])


_BUILD = {"hp_max": _hp, "balance_max": _balance, "spirit_max": _spirit, "mana_max": _mana, "temp_hp": _temp,
          "attack_melee": lambda ch: _attack(ch, "melee"), "attack_ranged": lambda ch: _attack(ch, "ranged"),
          "speed": _speed, "load": _load, "attention": _attention, "ot": _ot, "pain": _pain, "morale": _morale,
          "fast_healing": lambda ch: _per_tick(ch, "fast_healing"),          # package 55
          "regeneration": lambda ch: _per_tick(ch, "regeneration"),
          "base_slots": lambda ch: _more().base_slots(ch),                  # package 59 (GP31)
          "comfort_max": lambda ch: _more().comfort_max(ch)}               # package 59 (GP28)


def _more():
    from wp.model import sources_more
    return sources_more


def _status(ch, sid):
    """The effects of a status: one row per effect (target, value; a formula / "all" shown as its text)."""
    st = next(s for s in ch.statuses if s.sid == sid)
    ctx = dv.context(ch)
    rows = []
    for i, e in enumerate(ef.effects_of(st)):
        try:
            v = int(e.resolve(ctx))
        except Exception:              # noqa: BLE001 - a broken formula counts as 0 in a view (GOTCHAS)
            v = 0
        rule = "" if isinstance(e.value, int) else str(e.value)
        rows.append(_row("effect:%d" % i, e.target, EFFECT, v, on=st.active, rule=rule))
    return 0, rows


def _const(ch, number):
    """A rule constant (package 37, decision 1): its table value (rule), the character's override (stored) and every
    const:<id> effect (add / replace); the total is rules.const(); an unknown or non-numeric id: warning, total 0."""
    from wp.model import const_effects as ce
    cid = number[len(sr.CONST):]
    if cid not in rd.DEFAULTS or not rd.numeric(rd.DEFAULTS[cid]):
        return 0, [], "unknown_constant"
    rows = [_row("const_default", "source.const_default", RULE, rd.DEFAULTS[cid], derived=True, rule="constants.json")]
    stored_v = rd.stored(cid, ch)
    if stored_v != rd.DEFAULTS[cid]:
        rows.append(_row("const_override", "source.const_override", STORED, stored_v - rd.DEFAULTS[cid]))
    replaced = [n for _s, c, mode, n in ce.entries(ch) if c == cid and mode == ce.REPLACE]
    if replaced:                       # a replacing source: the value it sets stands instead of the table and override
        rows = [dict(r, counted=False) for r in rows]
    for src, c, mode, n in ce.entries(ch):
        if c == cid:
            rows.append(_row("const:" + src, src, MANUAL if src.startswith("source:") else EFFECT,
                             n if mode == "add" else n, manual=src.startswith("source:"),
                             rule="replace" if mode == ce.REPLACE else "",
                             counted=mode == "add" or n == replaced[-1]))
    return rd.const(cid, ch), rows, ""


def view(ch, number):
    if number.startswith(sr.CONST):
        total, rows, warn = _const(ch, number)
        target, _ = sr.target_of(number)
        return {"number": number, "total": int(total), "rows": tuple(rows), "target": target or "",
                "editable_target": bool(target), "effects_only": False, "warning": warn}
    if number.startswith(STATUS):
        total, rows = _status(ch, number[len(STATUS):])
        return {"number": number, "total": 0, "rows": tuple(rows), "target": "", "editable_target": False,
                "effects_only": True}
    from wp.model import skill_sources
    if number.startswith(skill_sources.PREFIX):      # package 58 (GP24): read-only, no manual rows
        from wp.model import situational as sit
        total, rows = skill_sources.view(ch, number[len(skill_sources.PREFIX):])
        return {"number": number, "total": int(total), "rows": tuple(rows + off_rows(ch, number)), "target": number,
                "editable_target": True, "effects_only": False, "situational": sit.situational(ch, number),
                "conditions": sit.conditions(ch, number)}
    from wp.model import ability_sources
    if number.startswith(ability_sources.PREFIX):    # package 62: read-only, no manual rows
        total, rows = ability_sources.view(ch, number[len(ability_sources.PREFIX):])
        return {"number": number, "total": int(total), "rows": tuple(rows + off_rows(ch, number)),
                "target": sr.target_of(number)[0], "editable_target": True, "effects_only": False}
    if sr.weapon_of(number) is not None:             # package 94: the hit / the damage of one attack
        rows = [_row(r.sid, r.name, MANUAL, r.value, on=r.on, manual=True, record="manual") for r in ch.source_rows
                if r.number == number and not r.when]
        return {"number": number, "total": sum(r["value"] for r in rows if r["on"]), "rows": tuple(rows),
                "target": sr.target_of(number)[0], "editable_target": True, "effects_only": False, "of_attack": True}
    from wp.model import sheet_sources
    if number.startswith(sheet_sources.PREFIX):      # package 66: read-only, no manual rows
        total, rows = sheet_sources.view(ch, number[len(sheet_sources.PREFIX):])
        return {"number": number, "total": int(total), "rows": tuple(rows), "target": "", "editable_target": False,
                "effects_only": False}
    if number.startswith(sr.POOL):
        total, rows = _pool(ch, number[len(sr.POOL):])
    elif number.startswith(sr.AC):
        total, rows = _ac(ch, number[len(sr.AC):])
    elif number in ("initiative", "cmb", "cmd") + SAVES:
        total, rows = _stat(ch, number)
    else:
        total, rows = _BUILD[number](ch)
    target, _ = sr.target_of(number)
    out = {"number": number, "total": int(total), "rows": tuple(rows), "target": target or "",
           "editable_target": bool(target), "effects_only": False}
    if number == "temp_hp":
        out["external"] = int(dv.temp_hp_external(ch))      # buffs: the statuses block shows them (package 35)
    if number == "load":                 # package 59 (GP41): the items that weigh, the unload, the limits
        out["load"] = _more().load_detail(ch)
    if number == "base_slots":           # package 59 (GP31): what takes the slots, the tower part
        out["base"] = _more().base_detail(ch)
    from wp.model import formula_vars as fv
    from wp.model import situational as sit
    out["situational"] = sit.situational(ch, number)        # package 36: never in the total, a row of their own
    out["conditions"] = sit.conditions(ch, number)
    out["cycle"] = bool(set(sit.targets_of(number)) & fv.cycles(ch))
    if number.startswith(sr.AC):         # package 35 (AC audit): every variant of the cell, named
        from wp.model import ac_zones_view as zv
        cell = zv.cells(ch)[number[len(sr.AC):]]
        out["variants"] = tuple((v["id"], v["label"], int(v["ac"])) for v in cell.get("variants", ()))
    return out
