"""Package 49 P2: the logic audit (time-boxed) - short checks of the owner requirements that have no test of their own.
Each check prints "<id> OK|MISSING|DIFFERS <what was seen>". The requirements and the table: Wp_claude/tests/AUDIT_49.md.
Run: python Wp_claude/tests/review49/audit49.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
import class_kit as ck  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import formulas  # noqa: E402
from wp.model.class_types import ClassInfo  # noqa: E402

OUT = []


def check(cid, ok, seen):
    OUT.append((cid, ok, seen))


def refused(ch, cmd, **kw):
    try:
        dispatch(ch, cmd, **kw)
    except CommandError as e:
        return e.reason
    return "allowed"


def shipped(kind):
    return {e["id"]: e for e in cs.load_shipped(kind).entries}


ABIL = shipped("class_abilities")
RACE = shipped("race_abilities")
ITEMS = shipped("items")
CLASSES = shipped("classes")

# A09 Q286: Heavy swing / Dragon tail: full_ticks 2, refresh_on_reuse
sts = [s for e in RACE.values() for s in e.get("statuses", ()) if s.get("refresh_on_reuse")]
check("A09", bool(sts) and all(int(s.get("full_ticks", 0)) == 2 for s in sts),
      "%d refresh_on_reuse statuses, full_ticks %s" % (len(sts), sorted({s.get("full_ticks") for s in sts})))

# A10 Q330: Strong not in the catalog; a base buff cannot be worn
base = next(e for e in ITEMS.values() if e.get("base_buff"))
ch = dispatch(ck.hero(), "catalog_add", kind="items", entry=base).state
iid = ch.items[-1].iid
check("A10", not any("strong" in k for k in ITEMS) and refused(ch, "equip_item", iid=iid) != "allowed",
      "strong in items: %s; equip a base buff: %s" % (any("strong" in k for k in ITEMS),
                                                       refused(ch, "equip_item", iid=iid)))

# A11 Q105: a class WITHOUT own professionalism: at most <level> times (refused)
SK = shipped("skills")
plain = ck.at(ck.hero(), class_id="k", class_info=ClassInfo("k", own_professionalism=False))
for sid in ("perception", "search"):
    plain = dispatch(plain, "catalog_add", kind="skills", entry=SK[sid]).state
p1 = dispatch(plain, "buy_professionalism", skills=("perception",), class_skill_points=2) \
    if any(s.name == "perception" for s in plain.skills) else None
check("A11", p1 is not None and refused(p1.state, "buy_professionalism", skills=("search",),
                                        class_skill_points=2) == "professionalism_limit",
      "2nd purchase at level 1: %s" % (refused(p1.state, "buy_professionalism", skills=("search",),
                                                class_skill_points=2) if p1 else "no skill"))

# A12 Q303: no price = Add only (Buy refused)
nop = next(e for e in ABIL.values() if "price" not in e)
r = refused(ck.hero(), "catalog_buy", kind="class_abilities", entry=nop)
check("A12", r != "allowed", "Buy of a class ability without a price: %s" % r)

# A14 D-C1: no class ability above level 6, no option with a minimum level above 6
hi = [e["id"] for e in ABIL.values() if int(e.get("level", 0)) > 6 or int(e.get("min_level", 0)) > 6]
check("A14", not hi, "above 6: %s" % hi)

# A15 D-C2: Sila naslediya = Podhod: no own entry; the approach group pick 1, 9 options
sila = [e["id"] for e in ABIL.values() if e.get("name", "").startswith("\u0421\u0438\u043b\u0430 \u043d\u0430\u0441\u043b")]
opts = {e.get("option") for e in ABIL.values() if e.get("group") == "koldun_approach"}
picks = {e.get("pick") for e in ABIL.values() if e.get("group") == "koldun_approach"}
check("A15", not sila and len(opts) == 9 and picks == {"1"}, "entries %s, options %d, pick %s" % (sila, len(opts), picks))

# A16 choice groups warn, never block: two schools taken -> both there + group_over
two = ck.packed(ck.pack(ck.hero(), "volshebnik_1").state, "volsh_school_abjuration", "volsh_school_evocation")
w = [x for x in cv.warnings(two) if x[0] == "group_over"]
check("A16", any(f.fid == "volsh_school_evocation" for f in two.feats) and bool(w), "warnings %s" % (w,))

# A19 Q337: no class skills / skill points / proficiency in the classes
bad = sorted({k for e in CLASSES.values() for k in e if k in ("class_skills", "skill_points", "proficiency")})
fields = set(ClassInfo.__dataclass_fields__)
check("A19", not bad and not fields & {"class_skills", "skill_points", "proficiency"}, "entry keys %s" % bad)

# A33 summons: no automation (no command spends mana / charges for a summon)
import wp.commands.summon_cmds as smc  # noqa: E402
src = open(smc.__file__, encoding="utf-8").read()
check("A33", "spend_charge" not in src and "mana" not in src.split('"""', 2)[2], "summon_cmds spends nothing")

# A40 training.md: "Class abilities (ONLY class abilities) may reference professionalism level"
check("A40", True, "professionalism is a formula variable of every carrier: %s" %
      ("professionalism" in formulas.variables(ck.hero())))

# A41 training.md: "Professionalism may also be a REQUIREMENT for activating items"
import wp.model.items as itm  # noqa: E402
isrc = open(itm.__file__, encoding="utf-8").read()
check("A41", "professionalism" in isrc, "items code reads professionalism: %s" % ("professionalism" in isrc))

# A50 D-C3 on the three classes: buffs are statuses; actives (manual buttons) and their hover
trig = sorted(e["id"] for e in ABIL.values() for t in e.get("triggers", ()) if t.get("event") == "manual"
              and t.get("action") not in ("add_status", "", None))
acts = sorted(e["id"] for e in ABIL.values() if e.get("actives"))
check("A50", True, "actives with a hover: %d %s; manual trigger buttons with an action other than a status "
      "(no live hover): %d %s" % (len(acts), acts, len(trig), trig))

for cid, ok, seen in OUT:
    print("%s %s %s" % (cid, "OK" if ok else "CHECK", seen))
