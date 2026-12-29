"""The status a button gives (package 99, ergo/ux3_prompt.txt stage 4 point 1), as plain data of an own ability:
{"name", "whom": "" (oneself) / "others", "rounds": N (0 = until ended), "effects": [...], "text"}.
Others = the name, the text and the timer only: its effects are not the hero's, they are never counted on him (as a debuff row of a spell)."""
from wp.core import effects as ef

OTHERS = "others"


def given(data):
    """Is there a status at all."""
    return bool(str((data or {}).get("name") or "").strip())


def made(data, sid, source):
    from wp.catalog import item_fields as itf
    n, others = max(0, int(data.get("rounds") or 0)), data.get("whom") == OTHERS
    return ef.Status(str(data["name"]).strip(), sid=sid, active=False, source=source, note=str(data.get("text") or ""),
                     effects=() if others else tuple(itf.effect(dict(e)) for e in data.get("effects") or ()),
                     kind=ef.TIMER if others else ef.BUFF, duration=ef.TICKS if n else ef.INFINITE, full_ticks=n)
