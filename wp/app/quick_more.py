"""The kinds of a cell that package 79 added: a page, an attack, a maneuver, a stance (the radial menus and the quick panel
share them: one kind, one press). Qt-free; what a press does: wp/ui/quick_run.py.

page = a page of Lite (in the full window: its tab); attack = a row of the attack list (id = the attack record); maneuver =
a maneuver of the sheet (the program has no "use" for one: a press shows its numbers, nothing is spent); stance = a feat that
is a stance (a press chooses it, one more press drops it)."""
from wp.app import hand_rows as hr
from wp.app import special_form as sf
from wp.app import special_rows as sr
from wp.app import org_data
from wp.app import icons as ic
from wp.app import attack_rows as ar
from wp.app import lite_data as ld
from wp.app import quick_cells as qc
from wp.i18n import numbers as num
from wp.model import pool_view as pv
from wp.model.stance_view import stance_view

NL = "\n"
ATTACK_ROW, MANEUVER_ROW = "attack", "maneuver"
FAVORITE = "maneuver:"                 # Character.favorites of a maneuver
TAB = "tab:"                           # package 80: a PAGE cell that is one tab of the full window (radial menu)


def tabs_of(page):
    """The tabs of the full window that a Lite page shows, in its order."""
    return tuple(k for k in page["panels"] if k in ld.TABS)


def page_of(session, pid):
    return next((p for p in ld.pages(session) if p["id"] == pid), None)


def attacks(session):
    """The attack rows of now (the off hand of a pair is the second attack of the same press: not a thing of its own)."""
    return tuple(r for r in ar.rows(session) if r["kind"] == ATTACK_ROW)


def maneuvers(session):
    return tuple(r for r in ar.rows(session) if r["kind"] == MANEUVER_ROW)


def is_favorite(session, mid):
    ch = session.character
    return FAVORITE + mid in ch.favorites or any(m.mid == mid and m.favorite for m in ch.maneuvers)


def favorite_maneuvers(session):
    """The marked maneuvers; none marked = all the available ones."""
    if session.character is None:
        return ()
    rows = maneuvers(session)
    marked = tuple(r for r in rows if is_favorite(session, r["id"]))
    return marked or tuple(r for r in rows if r["available"])


def attack_name(tr, r):
    name = r["name"] or tr("attack.unarmed")
    return tr("attack.way", name=name, way=r["way"]) if r.get("way") else name


def maneuver_names(session, tr):
    """{id: name} where no attack stands beside the name: two techniques of one name say their weapons, "Arc (Longbow)"."""
    rows = maneuvers(session)
    names, out = [r["name"] for r in rows], {}
    records = {m.mid: m for m in session.character.maneuvers} if len(set(names)) < len(names) else {}
    for r in rows:
        m = records.get(r["id"]) if names.count(r["name"]) > 1 else None
        kinds = m.special.only_kinds if m is not None and m.special is not None else ()
        known = dict(sf.kind_choices(session, m.required_group)) if kinds else {}
        out[r["id"]] = tr("attack.way", name=r["name"], way=", ".join(known.get(k, k) for k in kinds)) if kinds else r["name"]
    return out


def numbered(tr, rows):
    """Package 90: ((id, name, ...), ...) of a list to choose from: two of one name get a number, "Dagger (1)", "Dagger (2)"."""
    names = [name for _key, name, *_rest in rows]
    return tuple((key, tr("actives.same_name", name=name, n=names[:i + 1].count(name)) if names.count(name) > 1 else name, *rest)
                 for i, (key, name, *rest) in enumerate(rows))


def stances(session):
    return stance_view(session.character).stances if session.character is not None else ()


def ability_cells(session, fid):
    """((kind, id), ...) of an ability: its presses, its switch or the ability itself; a stance is a stance."""
    if any(s.fid == fid for s in stances(session)):
        return ((qc.STANCE, fid),)
    f = next((f for f in session.character.feats if f.fid == fid), None)
    if f is None:
        return ()
    own = tuple((qc.ABILITY, fid + qc.ACTIVE + a.aid) for a in f.actives)
    return own + (((qc.ABILITY, fid),) if not own or any(b.startswith("statuses:") for b in f.brought) else ())


SOUGHT = (qc.ATTACK, qc.SPELL, qc.MANEUVER, qc.STANDARD, qc.STANCE, qc.ABILITY, qc.SET, qc.CREATURE, qc.POOL, qc.ITEM)


def everywhere(session, tr, text, skill_name=None):
    """Package 87B B-1.11: one search over all kinds: ((id, name, hover, kind), ...). Package 90: a typed
    name gives first what is done with it (the attack, the spell), then the thing and the status of the same name."""
    kinds = SOUGHT + tuple(k for k in qc.KINDS if k not in SOUGHT) if text.strip() else qc.KINDS
    return tuple(row + (kind,) for kind in kinds for row in qc.choices(session, tr, kind, text, skill_name))[:qc.LIMIT]


def rows(session, tr, kind):
    """((id, name, hover), ...) of the chooser."""
    if kind == qc.PAGE:
        return [(p["id"], ld.page_name(tr, p), "") for p in ld.pages(session)]
    if session.character is None:
        return []
    if kind == qc.SET:                 # package 87B B-1.12
        return [(hid, name, words) for hid, name, words, _gone in hr.sets(session)]
    if kind == qc.CREATURE:            # package 89A A6
        from wp.app import creature_cells
        return creature_cells.rows(session, tr)
    if kind == qc.POOL:                # package 88 B1
        return [("%s:%s" % (p.pid, what), pool_words(tr, p, what), "") for p in session.character.pools for what in presses_of(p)]
    if kind == qc.ATTACK:
        return list(numbered(tr, [(r["id"], attack_name(tr, r), "") for r in attacks(session)]))
    if kind == qc.MANEUVER:
        names = maneuver_names(session, tr)
        return [(r["id"], names[r["id"]], "") for r in maneuvers(session)]
    if kind == qc.STANDARD:            # package 83 E4: the maneuvers everybody has
        from wp.app import standard_rows as sdr
        return [(r["id"], r["name"], r["text"]) for r in sdr.rows(session, tr)]
    return [(s.fid, s.title, "") for s in stances(session)]


def damage_short(r):
    """The damage of an attack row without the types: "1d8+3"."""
    if r["dice"]:
        return r["dice"] + (num.signed(r["damage"]) if r["damage"] else "")
    return num.signed(r["damage"])


def _page(session, tr, cell):
    if cell["id"].startswith(TAB):
        return qc.State(tr("tab." + cell["id"][len(TAB):]))
    p = page_of(session, cell["id"])
    return None if p is None else qc.State(ld.page_name(tr, p))


def _attack(session, tr, cell):
    r = next((r for r in attacks(session) if r["id"] == cell["id"]), None)
    if r is None:
        return None
    why = "" if r["available"] else tr("attack.missing", items=", ".join(r["missing"]) or "?")
    hit = num.signed(r["to_hit"])
    return qc.State(attack_name(tr, r), hit, bool(why), why=why, text=tr("quick.attack_line", hit=hit, damage=damage_short(r)),
                    mark=ic.attack(session, r), stamp=org_data.stamp(session, r["weapon"]))


def maneuver_lines(tr, r):
    """The numbers of a maneuver with every weapon, its price, save and texts."""
    out = [tr("attack.maneuver_weapon", name=n or tr("attack.unarmed"), hit=num.signed(h), dmg=num.signed(d),
              cmb=num.signed(c)) for n, h, d, c in r["weapons"]] or [tr("attack.maneuver_none")]
    return out + [x for x in (sr.price_text(tr, r), sr.save_text(tr, r), r["text"], r["text_hit"]) if x]


def _maneuver(session, tr, cell):
    r = next((r for r in maneuvers(session) if r["id"] == cell["id"]), None)
    if r is None:
        return None
    why = "" if r["available"] else sr.reason_text(tr, r).replace(NL, "; ")
    return qc.State(maneuver_names(session, tr)[r["id"]], "", bool(why), why=why, text=NL.join(maneuver_lines(tr, r)),
                    mark=ic.of_maneuver(session, r))


def _stance(session, tr, cell):
    s = next((s for s in stances(session) if s.fid == cell["id"]), None)
    if s is None:
        return None
    f = next(f for f in session.character.feats if f.fid == s.fid)
    return qc.State(s.title, active=s.active, text=f.text)


def _standard(session, tr, cell):
    from wp.app import standard_rows as sdr
    r = sdr.row(session, tr, cell["id"])
    if r is None:
        return None
    return qc.State(r["name"], "%+d" % r["number"], text=r["text"])


def _set(session, tr, cell):
    r = next((r for r in hr.sets(session) if r[0] == cell["id"]), None)
    if r is None:
        return None
    _hid, name, words, gone = r
    return qc.State(name, active=hr.held(session, cell["id"]), why=tr("arms.set_gone") if gone else "", text=words,
                    slot="hands")


PLUS, MINUS = "+", "-"


def presses_of(p):
    """What a cell of a resource does: one more, one less, an action of the resource (package 88 B1); a transfer asks how many: it
    stays at the resource."""
    return (PLUS, MINUS) + tuple(a.aid for a in p.actions if a.kind != "transfer")


def pool_words(tr, p, what):
    if what in (PLUS, MINUS):
        return "%s %s1" % (p.name, "+" if what == PLUS else "\u2212")
    a = next(a for a in p.actions if a.aid == what)
    return "%s: %s" % (p.name, a.name or tr("pool_action." + a.kind))


def pool_of(session, cell):
    """(the resource, what the press does) of a cell, or None."""
    pid, _sep, what = cell["id"].rpartition(":")
    p = next((p for p in session.character.pools if p.pid == pid), None)
    return (p, what) if p is not None and what in presses_of(p) else None


def spenders(session, pid):
    """((ability, button, name, words, are there points), ...): what is paid from this resource (package 88 B2)."""
    ch, out, head = session.character, [], "pool:%s:" % pid
    have = next((int(p.current) for p in ch.pools if p.pid == pid), 0)
    for f in ch.feats:
        for a in getattr(f, "actives", ()):
            if a.spend.startswith(head):
                price = a.spend[len(head):]
                out.append((f.fid, a.aid, a.name, a.text, have >= (int(price) if price.isdigit() else 1)))
    return tuple(out)


def gauges(session):
    """((id, name, points, maximum or 0, ((cause, is it on), ...)), ...) of the resources a combat changes by itself."""
    ch = session.character
    return () if ch is None else tuple((p.pid, p.name, max(0, int(p.current)), pv.max_of(ch, p) or 0, tuple((c, c not in p.auto_off) for c in p.auto))
                                       for p in ch.pools if p.auto)


def _pool(session, tr, cell):
    got = pool_of(session, cell)
    if got is None:
        return None
    p, what = got
    have, most = max(0, int(p.current)), pv.max_of(session.character, p)
    stop = have <= 0 if what != PLUS else bool(most) and have >= most
    return qc.State(pool_words(tr, p, what), str(have), stop, text="%s: %d%s" % (p.name, have, " / %d" % most if most else ""))


def _creature(session, tr, cell):
    from wp.app import creature_cells
    return creature_cells.state(session, tr, cell)


_SHOW = {qc.POOL: _pool, qc.CREATURE: _creature, qc.SET: _set, qc.PAGE: _page, qc.ATTACK: _attack, qc.MANEUVER: _maneuver, qc.STANCE: _stance, qc.STANDARD: _standard}


def state(session, tr, cell):
    """What the cell shows now; None = the character has no such thing."""
    if session.character is None and cell["kind"] != qc.PAGE:
        return None
    return _SHOW[cell["kind"]](session, tr, cell)
