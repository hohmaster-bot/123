"""The words of a resource (package 68): its source, its actions, its rule of restoring (no Qt; the window and the
tests read them). `info` is one row of the resources view "pool_info" (wp/model/pool_actions.py)."""
from wp.core import resource_types as rt

RESOURCES, ACCOUNT, CLASS_TAB = rt.RESOURCES, rt.ACCOUNT, rt.CLASS_TAB    # the places (wp/ui imports no wp.core, D25)


def _res(tr, name):
    """A resource name: the id of a sheet resource by its text, a pool by its own name."""
    key = "resource." + str(name)
    text = tr(key)
    return name if text == key else text


def label(tr, act, back=False):
    """The button of an action: its own name, else the words of its kind."""
    own = act["back_name"] if back else act["name"]
    if own:
        return own
    if act["kind"] == "transfer":
        a, b = _res(tr, act["source"]), _res(tr, act["target"])
        return tr("pool_action.transfer", source=b if back else a, target=a if back else b)
    return tr("pool_action." + act["kind"], n=act["amount"])


def action_line(tr, act, back=False):
    """One hover line: the action, the rate, the cost in actions (a record: nothing is spent by itself)."""
    text = label(tr, act, back)
    if act["kind"] == "transfer":
        a, b = _res(tr, act["source"]), _res(tr, act["target"])
        left, right = (1, act["ratio"]) if back else (act["ratio"], 1)
        text = tr("pool_action.line", label=text, source=b if back else a, target=a if back else b, left=left,
                  right=right)
    if act["cost_actions"]:
        text += tr("pool_action.cost", n=act["cost_actions"])
    return text


def both_line(tr, act):
    """One line for a both-ways transfer (a hover stays short)."""
    text = tr("pool_action.both", label=label(tr, act), back=label(tr, act, True), left=act["ratio"], right=1,
              source=_res(tr, act["source"]), target=_res(tr, act["target"]))
    return text + (tr("pool_action.cost", n=act["cost_actions"]) if act["cost_actions"] else "")


def source_line(tr, info):
    """"otkuda: Rezervuar magii (klass)"; "" = a resource added by hand."""
    name, kind = info["origin"]
    if not name:
        return tr("pool.by_hand")
    named = tr("tip.record", name=name, kind=tr("sources.record." + kind)) if kind else name
    return tr("pool.from", name=named)


def hover_lines(tr, info):
    """The lines the hover of a resource adds: the source, when it comes back, the actions."""
    out = [source_line(tr, info), tr("pool.restore.combat" if info["idle"] else "pool.restore." + info["restore"])]
    return tuple(out + [both_line(tr, a) if a["both_ways"] else action_line(tr, a) for a in info["actions"]])
