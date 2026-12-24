"""use_active (package 49, owner D-C3; read side and the field mark: wp/model/actives.py).

use_active(fid, aid): presses the panel button of a class ability active. It does exactly what the active data says,
in this order, as ONE command (one journal line, one undo step):
- spend "feat:<id>": one charge of that ability (spend_charge rules: refused at 0 charges or on cooldown);
  "pool:<id>:<n>": n of that pool (spend_pool rules: refused when short; the Otstupnik secrets);
- drop_status: that status (or "tag:<tag>": every status with the tag) is switched off (the field mark of a
  one-shot school ability, kind (b));
- set_overload N: the overload becomes N (Kontrol' polya: 4; Stabil'naya magiya: 0);
- the field marks drop when the overload is 0 (the school text);
- add_status: that status is switched on for its own duration (the one-shot ability's own effect, kind (b)).
Nothing else is automated: the conditions the text names (the overload at least twice the max circle, "first round")
stay the player's (the GM polices it; the hover shows the numbers).
"""
from dataclasses import replace

from wp.commands import changes
from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.core import effects as ef
from wp.model import actives as ac
from wp.model import movement
from wp.model import stance_view as stv

TAG = "tag:"


def _dropped(s, what):
    """drop_status: a status id, or "tag:<tag>" (every status with the tag: "tag:field_mark" = every school mark)."""
    return what[len(TAG):] in s.tags if what.startswith(TAG) else s.sid == what


OVERLOAD_LOW = "active_overload_low"


@command
def use_active(ch, fid="", aid="", asked=None):
    """Package 55 (owner, Dozhd' magii): asked = the enemy-side number the player typed for an active with "ask"
    (None = 0); info "asked" = (base number, asked, total) ("krug N + uyazvimosti"). Negative is refused."""
    f, a = ac.find(ch, fid, aid)
    if a is None:
        raise CommandError("no active %r of %r" % (aid, fid), "not_found", values=("actives", "%s/%s" % (fid, aid)))
    if not stv.reached(ch, f):                 # package 83 A8: an own ability of a higher level
        raise CommandError("%s works from level %d" % (f.title, f.class_level), "ability_level",
                           values=(f.title, f.class_level))
    new, info = ch, {}
    if getattr(a, "ask", ""):
        n = int(asked or 0)
        if n < 0:
            raise CommandError("the typed number cannot be negative", "out_of_range", values=(n, 0, None), min=0)
        base = ac.asked_base(ch, a)
        value = int(base[1]) if base is not None else 0
        info["asked"] = (value, n, ac.asked_total(ch, a, value, n))
    if a.min_overload:                         # package 54 (Q366): the overload condition warns, never blocks
        from wp.model import class_view as cv
        need = cv.formula_value(ch, a.min_overload)
        if int(ch.overload) < need:
            info["warnings"] = (OVERLOAD_LOW,)
            info["overload_needed"] = need
    ref = ac.spend_ref(a)
    if ref:
        r = REGISTRY["spend_charge"](new, owner_kind="feat", owner_id=ref)
        new, info["left"] = r.state, r.info.get("left")
    pid, n = ac.spend_pool(a, new, fid)
    if pid:
        new = REGISTRY["spend_pool"](new, pid=pid, n=n).state
    target, n = ac.spend_res(a)
    if target:                                 # package 79b: mana, spirit, slots; refused when short, like a pool
        have = changes.value(new, target)
        if have is None or have < n:
            raise CommandError("not enough %s: %s of %d" % (target, have, n), "not_enough_resource", values=(n, have or 0))
        new = changes.apply(new, target, -n, a.name)
    if a.drop_status:
        new = replace(new, statuses=tuple(ef.deactivate(s) if s.active and _dropped(s, a.drop_status) else s
                                          for s in new.statuses))
    if a.set_overload >= 0:
        new = replace(new, overload=int(a.set_overload))
        info["overload"] = new.overload
    new = ac.drop_marks(new)
    if a.add_status:
        new = REGISTRY["activate_status"](new, sid=a.add_status).state
    if a.moves or f.moves:                     # package 87A M3; once, also when its status was switched on above
        new = replace(new, moves_round=ch.moves_round)
        new = movement.moved(new)
        info["moved"] = 1
    return commit(new, "use_active", "%s %s" % (fid, aid), info)
