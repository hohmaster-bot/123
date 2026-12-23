"""Taking a stance (package 83 D2): a price with several options is asked which one; closed = not taken."""
from wp.app import press_data as pd


def price_words(tr, rows):
    """"10 spirit / 1 BP / 4 mana" of the price options rows."""
    return " / ".join("%d %s" % (amount, name or tr("resource." + key)) for key, amount, name, _have in rows)


def take(win, run, fid):
    """The stance fid (None = none) with its price; the result of the command, None when the question was closed."""
    ch = win.session.character
    feat = next((f for f in ch.feats if f.fid == fid), None) if fid and fid != ch.active_stance else None
    key = ""
    if feat is not None and len(feat.stance_price) > 1:
        rows = pd.stance_options(ch, feat)
        choices = tuple((k, "%d %s" % (amount, name or win.tr("resource." + k))) for k, amount, name, _have in rows)
        key = win.ask_choice(win.tr("stance.pay_ask", name=feat.title or fid), choices, rows[0][0])
        if not key:
            return None
    return run("set_active_stance", fid=fid, pay=key)
