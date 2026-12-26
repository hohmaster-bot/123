"""Records of the character resources (package 13 C the pool; package 68 where / order / icon / actions, the pools a
carrier brings, the player's own counters; RULES/resources.md "Resources from sources"). Frozen data, no logic.

WHERE (a pool): resources = the combat resource column; account = the group "Uchyot" under it; class_tab = the Class
tab only; reminder = a reminder line only.
PoolAction: what the source lets the player do with the resource, as data (commands/pool_action_cmds.py runs it):
  kind spend / restore: `amount` points (a number or a formula) off / onto the pool;
  kind transfer: points move between two resources, `source` -> `target` ("self" = the pool itself, mana, spirit,
  balance, bp, comfort or pool:<id>); `ratio` points of `source` make one point of `target`; both_ways = also back;
  `amount` = the offered number of target points. cost_actions is a record only: nothing is spent by itself.
PoolGrant: a resource an item / a feat / a status brings (Item.pools ...): the live pool with its current value is in
  Character.pools with the source "<kind>:<carrier id>:<grant id>" (wp/model/pool_sources.py keeps the two together).
"""
from dataclasses import dataclass
from typing import Any, Optional, Tuple

RESOURCES, ACCOUNT, CLASS_TAB, REMINDER = WHERE = ("resources", "account", "class_tab", "reminder")
SPEND, RESTORE, TRANSFER = ACTION_KINDS = ("spend", "restore", "transfer")
SELF = "self"


@dataclass(frozen=True)
class PoolAction:
    aid: str                           # id inside the pool (from the data or made by the program)
    name: str = ""                     # the button; "" = the words of the kind
    back_name: str = ""                # the button of the way back (both_ways)
    kind: str = SPEND                  # one of ACTION_KINDS
    amount: Any = 1                    # a number or a formula (spend / restore); the offered number of a transfer
    source: str = ""                   # transfer: what gives
    target: str = ""                   # transfer: what gets
    ratio: int = 1                     # transfer: points of the source for one point of the target
    both_ways: bool = False
    cost_actions: int = 0              # shown only
    gives: Any = ""                    # transfer (package 89B): one point of the source gives this many (a formula), the
                                       # last point as much as fits ("1 BP = a third of the maximum"); "" = by the ratio
    rest: bool = False                 # only out of combat; it stands in the window of the short rest too
    empties: str = ""                  # package 89B: the id of a pool this action empties


@dataclass(frozen=True)
class ResourcePool:
    """Character-level resource pool (Ki-like; resources.md "Resource pools", package 13 C)."""
    pid: str                           # stable id (made from the name)
    name: str
    max: Any = 0                       # a number or a formula string (buffs.md "Formulas", package 14 C)
    current: int = 0                   # stored and shown as is (above the max allowed, package 16 A6)
    restore: str = "manual"            # short_rest / long_rest / combat_start / manual: restores to max
    source: str = ""                   # "template:<id>" (package 16 G6), "class:<id>", "item:<iid>:<grant>" (pkg 68)
    where: str = RESOURCES             # package 68: one of WHERE
    order: int = 0                     # package 68: the place inside its group (equal = as taken)
    icon: str = ""                     # package 68: an icon id, a placeholder (no pictures yet)
    remind: bool = False               # package 68: also a line in the reminders
    actions: Tuple[PoolAction, ...] = ()               # package 68
    combat_start: Any = ""             # package 85: the value a combat starts with (number / formula); "" = kept
    auto: Tuple[str, ...] = ()         # package 88: what changes it by itself in a combat (model/gauge.py)
    auto_off: Tuple[str, ...] = ()     # of those, the ones the player switched off


@dataclass(frozen=True)
class PoolGrant:
    """A resource a carrier brings (package 68)."""
    pid: str
    name: str = ""
    max: Any = 0
    start: Any = ""                    # the first current value (a number or a formula); "" = the max
    restore: str = "manual"
    where: str = RESOURCES
    order: int = 0
    icon: str = ""
    remind: bool = False
    actions: Tuple[PoolAction, ...] = ()
    combat_start: Any = ""
    auto: Tuple[str, ...] = ()         # package 88
    auto_off: Tuple[str, ...] = ()


@dataclass(frozen=True)
class OwnCounter:
    """A counter the player made for himself (package 68): shown in "Uchyot" as "Name (number)"."""
    cid: str
    name: str
    value: int = 0
    max: Optional[int] = None          # None = no maximum


# ------------------------------------------------------------------ catalog data -> records
def _known(d, cls):
    import dataclasses
    names = {f.name for f in dataclasses.fields(cls)} | {"id", "from", "to"}
    bad = sorted(set(d) - names)
    if bad:
        raise ValueError("unknown %s fields: %s" % (cls.__name__, ", ".join(bad)))


def where_of(value):
    where = str(value or RESOURCES)
    if where not in WHERE:
        raise ValueError("unknown place of a resource %r" % where)
    return where


def actions_from_data(rows):
    """[{"id", "kind", "name", "from", "to", "ratio", "both_ways", "amount", "cost_actions"}] -> PoolAction records."""
    out = []
    for i, d in enumerate(rows or ()):
        _known(d, PoolAction)
        kind = str(d.get("kind", SPEND))
        ratio = int(d.get("ratio", 1))
        if kind not in ACTION_KINDS or ratio < 1:
            raise ValueError("bad resource action %r" % (d,))
        out.append(PoolAction(str(d.get("id") or "action_%d" % (i + 1)), str(d.get("name", "")),
                              str(d.get("back_name", "")), kind, d.get("amount", 1), str(d.get("from", "")),
                              str(d.get("to", "")), ratio, bool(d.get("both_ways", False)),
                              int(d.get("cost_actions", 0)), d.get("gives", ""), bool(d.get("rest", False)), str(d.get("empties", ""))))
    return tuple(out)


def grants_from_data(rows):
    """The field "pools" of an item, a feat or a status of the catalog -> PoolGrant records ("start" absent = full)."""
    out = []
    for i, d in enumerate(rows or ()):
        _known(d, PoolGrant)
        out.append(PoolGrant(str(d.get("id") or "pool_%d" % (i + 1)), str(d.get("name", "")), d.get("max", 0),
                             d.get("start", ""), str(d.get("restore", "manual")), where_of(d.get("where")),
                             int(d.get("order", 0)), str(d.get("icon", "")), bool(d.get("remind", False)),
                             actions_from_data(d.get("actions")), d.get("combat_start", ""),
                             tuple(str(x) for x in d.get("auto", ())), tuple(str(x) for x in d.get("auto_off", ()))))
    return tuple(out)


def grants_to_data(grants):
    """The records as catalog data again (a status kept as the player's own source)."""
    import dataclasses

    def plain(rec, defaults, names):
        out = {"id": getattr(rec, names[0])}
        for f in dataclasses.fields(rec):
            v = getattr(rec, f.name)
            if f.name != names[0] and v != getattr(defaults, f.name):
                out[names[1].get(f.name, f.name)] = v
        return out
    rows = []
    for g in grants:
        d = plain(dataclasses.replace(g, actions=()), PoolGrant(""), ("pid", {}))
        if g.actions:
            d["actions"] = [plain(a, PoolAction(""), ("aid", {"source": "from", "target": "to"})) for a in g.actions]
        rows.append(d)
    return rows
