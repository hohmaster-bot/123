"""What the windows show of a special attack (package 83 C3), without Qt: the facts of one record and their words.
attack_rows.maneuver_row puts facts() into its row; tr writes price, reasons and the save."""
from wp.model import maneuver_view as mv
from wp.model import press
from wp.model import records as rec
from wp.model import special as spc

SHORT_KINDS = ("balance", "spirit", "mana", "reactions", "pool", "charges")


def facts(ch, m, view):
    """The keys of a maneuver row beside the numbers. m = the record, view = its maneuver_view."""
    sp = spc.of(m)
    records = {r.rid: r for r in rec.records(ch)}
    used = [records.get(w.record) for w in view.weapons]
    pens = tuple(spc.penalty(ch, m, r) for r in used)
    extra = spc.extras(ch, m)
    prices = tuple((p.kind, p.need, p.name, p.have) for p in spc.prices(ch, m))
    gives = []
    if sp.give_pool and sp.give_amount:
        pool = spc.find_pool(ch, m, sp.give_pool)
        gives.append(("pool", sp.give_amount, pool.name if pool is not None else sp.give_pool))
    if sp.give_balance:
        gives.append(("balance", sp.give_balance, ""))
    if sp.give_balance_max:
        gives.append(("balance_max", sp.give_balance_max, ""))
    if sp.give_status.get("name"):
        gives.append(("status", 0, str(sp.give_status["name"])))
    titles = {f.fid: f.title or f.fid for f in ch.feats}
    return {"pair": bool(sp.pair_kinds), "of_group": m.required_group, "icon": m.icon,       # package 87B
            # an attack with a weapon (wheel F2, under the weapon in the list), else one of the usual maneuvers (F4)
            "weapon": bool(sp.roll == "" or m.required_group or m.required_tags or sp.only_kinds),
            "targets": max(1, ch.target_counts.get(m.mid, 1)) if sp.targets else 0,     # package 87A: the last answer
            "moves": m.moves, "maxed": sp.max_damage, "if": (sp.if_text, sp.if_to_hit, sp.if_damage),
            "auto_hit": sp.auto_hit, "roll": sp.roll, "damage_mode": sp.damage_mode, "heals": sp.heals, "maneuver": sp.maneuver, "if_more": tuple(spc.if_damage(ch, m, w.view) for w in view.weapons),
            "records": tuple(w.record for w in view.weapons),
            "needs": tuple(w.need for w in view.weapons),          # package 84: the level each weapon still needs
            "prices": prices, "balance_all": sp.balance_all, "pool_all": sp.pool_all,
            "actions": press.of(m, press.attack(ch)), "gives": tuple(gives),
            "strikes": tuple(spc.strikes(ch, m, r) for r in used), "extra": extra, "extra_hit": sp.extra_to_hit,
            "penalties": pens, "save": spc.save_dc(ch, m), "text_hit": sp.text_hit,
            "text": m.description if m.special is not None else "",     # an old record is copied as before
            "level": m.required_level if m.required_group else 0,
            "stances": tuple(titles.get(i, i) for i in spc.stance_needed(ch, m))}


def pays(row):
    """The press takes or gives something of the sheet, in combat and out of it."""
    return bool(row["prices"] or row["gives"])


def _price_part(tr, kind, need, name, row):
    if kind == "balance" and row["balance_all"]:
        return tr("special.price.balance_all")
    if kind == "pool":
        key = "special.price.pool_all" if row["pool_all"] else "special.price.pool"
        return tr(key, n=need, name=name)
    return tr("special.price." + kind, n=need)


def price_text(tr, row):
    """"2 bal., +2 Iskry": the price, then what it gives; the usual one action is not said."""
    out = []
    if row["actions"] != 1:
        out.append(tr("special.price.actions", n=row["actions"]))
    if row.get("moves"):
        out.append(tr("moves.mark"))
    out += [_price_part(tr, kind, need, name, row) for kind, need, name, _have in row["prices"]]
    for kind, n, name in row["gives"]:
        if kind == "status":
            out.append(tr("special.gives.status", name=name))
        elif kind == "balance":
            out.append(tr("special.gives.balance", n=n))
        elif kind == "balance_max":
            out.append(tr("special.gives.balance_max", n=n))
        else:
            out.append(tr("special.gives.pool", n=n, name=name))
    return ", ".join(out)


def reason_text(tr, row):
    """Why it is grey, one line a reason."""
    out = []
    for r in row["reasons"]:
        if r == spc.NEEDS_STANCE:
            out.append(tr("special.reason.stance", name=", ".join(row["stances"])))
        elif r.startswith(spc.SHORT) and r[len(spc.SHORT):] in SHORT_KINDS:
            kind = r[len(spc.SHORT):]
            name = next((n for k, _need, n, _have in row["prices"] if k == kind), "")
            out.append(tr("special.reason.short_" + kind, name=name))
        else:
            out.append(tr("maneuver.reason." + r))
    return "\n".join(out)


def need_of(row, record):
    """The level the weapon of this attack still needs for the row (0 = it works with it)."""
    return row["needs"][row["records"].index(record)] if record in row["records"] else 0


def level_text(tr, need):
    return tr("maneuver.reason." + mv.GROUP_LEVEL + str(need))


def why_with(tr, row, record):
    """Why the row is grey under the weapon of this attack, "" = it works with it."""
    need = need_of(row, record)
    if need:
        return level_text(tr, need)
    return "" if row["available"] else reason_text(tr, row)


def save_text(tr, row):
    """"Spasbrosok: Stojkost' SL 20"; "" without one."""
    if not row["save"]:
        return ""
    kind, dc = row["save"]
    return tr("special.save", save=tr("number." + kind), dc=dc)
