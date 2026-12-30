"""What the window of the feats shows (queue task 60 A; the drawing ux_feats.html), without Qt: the branches with their counts, the rows as a
tree (a feat under its deepest parent of the branch, the ones with fewer needs higher), the needs with their marks, the ways, the
price of now. The rules: wp/model/feat_needs.py. A feat out of the owner's tree stands in the branch OTHER."""
from typing import NamedTuple, Tuple

from wp.app import ui_data
from wp.model import feat_needs as fn
from wp.model.formula_vars import PROFESSIONALISM
from wp.model.group_sources import SOURCE as GROUP
from wp.rules_data import rules as rd

ALL, OTHER = "", "other"
KIND = "feats"


class Row(NamedTuple):
    fid: str
    name: str
    branch: str
    depth: int
    price: int
    have: int                          # how many times it is on the sheet
    needs: Tuple[Tuple[str, object], ...]      # (words, True / False / None)
    again: bool                        # it may be taken again


def entries(session):
    """{id: entry} of the feats this rule set shows; the owner's tree is always whole."""
    from wp.app import module_view as mv
    rows = ui_data.catalog_index(session, ui_data.ALL, KIND, fields={"module": mv.HERE})["rows"]
    out = {r.id: r.entry for r in rows}
    missing = [i for i in fn.tree() if i not in out]
    if missing:
        every = {e["id"]: e for e in ui_data.catalog_all(session, KIND)}
        out.update({i: every[i] for i in missing if i in every})
    groups = group_ids(session)
    return {i: e for i, e in out.items() if i not in groups}


def group_ids(session):
    """The ids of every weapon group of the catalog: a feat of the same id is the stance of that group, not a feat (package 101, A11)."""
    return {e["id"] for e in ui_data.catalog_all(session, "weapon_groups")}


def is_training(session, f):
    """Does this record of the hero belong to "Training": a weapon group, its stance, a course."""
    return f.source.startswith(GROUP) or f.source == PROFESSIONALISM or f.fid.partition(".")[0] in group_ids(session)


def words(session, tr, found, need):
    """One need in words: "Str 13", "BAB 4", the name of the feat, "Acrobatics 5"."""
    if need.kind == "stat":
        return "%s %d" % (tr("stat_short." + need.ref[0]), need.value)
    if need.kind == "bab":
        return tr("ns.feats.bab", n=need.value)
    if need.kind == "feat":
        return tr("ns.feats.or").join(str(found[i]["name"]) if i in found else i for i in need.ref)
    if need.kind == "skill":
        return "%s %d" % (skill_name(session, need.ref[0]), need.value)
    if need.kind == "level":
        of = need.text
        return tr("ns.feats.caster", n=need.value) if of == fn.CASTER else tr("ns.feats.class_level", name=of[len(fn.CLASS):], n=need.value)
    return need.text


def skill_name(session, sid):
    e = ui_data.catalog_entry(session, "skills", sid)
    return str(e["name"]) if e is not None else sid


def _count(ch, fid):
    return sum(1 for f in ch.feats if f.fid == fid or f.source == fn.SOURCE + fid)


def rows(session, tr):
    """{id: Row} of every feat."""
    ch, found, out = session.character, entries(session), {}
    names = {}
    with rd.using(ch):
        for fid, e in found.items():
            node = fn.tree().get(fid)
            needs = fn.needs(ch, fid)
            said = []
            for n in needs:
                key = (n.kind, n.ref, n.value, n.text)
                if key not in names:
                    names[key] = words(session, tr, found, n)
                said.append((names[key], n.met))
            cost = ct_price(ch, e)
            out[fid] = Row(fid, str(e["name"]), node["branch"] if node else OTHER, node["depth"] if node else 0, cost, _count(ch, fid), tuple(said), bool(e.get("repeatable")))
    return out


def ct_price(ch, entry):
    from wp.commands import catalog_take_cmds as ct
    return int(ct.price(KIND, entry, ch) or 0)


def branches(table):
    """((branch, how many), ...): the largest first, what is out of the tree last."""
    count = {}
    for r in table.values():
        count[r.branch] = count.get(r.branch, 0) + 1
    return tuple(sorted(count.items(), key=lambda x: (x[0] == OTHER, -x[1])))


def tree(table, branch):
    """((Row, indent), ...) of one branch: a feat under its deepest parent of the same branch."""
    mine = {i: r for i, r in table.items() if r.branch == branch}
    kids, roots = {}, []
    for i in mine:
        parents = [p for p in (fn.tree().get(i) or {}).get("parents", ()) if p in mine and p != i]
        kids.setdefault(max(parents, key=lambda p: mine[p].depth), []).append(i) if parents else roots.append(i)
    out, seen = [], set()

    def put(ids, depth):
        for i in sorted(ids, key=lambda i: len(mine[i].needs)):
            if i not in seen:
                seen.add(i)
                out.append((mine[i], depth))
                put(kids.get(i, ()), depth + 1)
    put(roots, 0)
    return tuple(out)


def way(name):
    return next((w for w in fn.paths() if w["name"] == name), None)


def opens(table, fid):
    """The names of the feats that ask for this one."""
    return tuple(table[i].name for i, v in fn.tree().items() if i in table and any(q["kind"] == "feat" and fid in fn.refs(q) for q in v["reqs"]))


def url(fid):
    return str((fn.tree().get(fid) or {}).get("url") or "")


def ways():
    return tuple(w["name"] for w in fn.paths())


def refusal(session, fid, own=None):
    """Why it cannot be bought now, None = it can."""
    return ui_data.catalog_offer(session, KIND, fid, **({"own_price": own} if own is not None else {})).get("buy")


def take(session, fid, own=None):
    """The parameters of catalog_buy."""
    return dict(ui_data.take_params(session, KIND, fid), **({"own_price": own} if own is not None else {}))
