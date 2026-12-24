"""Package 84 part B: what happened to the things at the end of a mission, in words - the sections of the window and the
tail of the journal line. Empty sections are not shown. Qt-free; the report is wp/model/mission.wear."""
from wp.rules_data import rules as rd


def lines(tr, res):
    """The sections of the result of end_mission, as texts."""
    def values(key):
        return list(res.get(key) or ())
    hp, n = int(rd.const("mechanics.wear_hp")), int(rd.const("mechanics.wear_charges"))
    out = []
    if res.get("brand") and values("saved"):
        out.append(tr("mission.brand", name=res["brand"]))
    if values("saved"):
        out.append(tr("mission.saved", list=", ".join(values("saved"))))
    lost = [tr("mission.of", name=name, left=left, most=most)
            for name, left, most in zip(values("hp_names"), values("hp_left"), values("hp_most"))]
    if lost:
        out.append(tr("mission.lost", n=hp, list=", ".join(lost)))
    spent = ["%s (%s)" % pair for pair in zip(values("spent_names"), values("spent_left"))]
    if spent:
        out.append(tr("mission.spent", n=n, list=", ".join(spent)))
    broke = [tr("mission.no_hp", name=x) for x in values("broke_hp")]
    broke += [tr("mission.no_charges", name=x) for x in values("broke_empty")]
    if broke:
        out.append(tr("mission.broke", list=", ".join(broke)))
    return out or [tr("mission.nothing")]


def rolls(tr, res):
    """The line of the rolls, or "" (no chance: nothing was rolled)."""
    got = ["%s %s" % pair for pair in zip(res.get("roll_names") or (), res.get("roll_values") or ())]
    return tr("mission.rolls", pct=res.get("chance", 0), list=", ".join(got)) if got else ""


def full(tr, res):
    return lines(tr, res) + ([rolls(tr, res)] if rolls(tr, res) else [])
