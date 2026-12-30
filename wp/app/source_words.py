"""Where an ability of the hero comes from, in words (package 101, B10): "race Ragmal", "Wizard, level 1", "training (200)", "editor", the
carrier it hangs on. Without Qt."""
from wp.app import gear_data as gd
from wp.model import links

RACE, CLASS = "race:", "class:"


def of(session, tr, f):
    """The source of a feat record; the carrier the player chose is said first."""
    ch = session.character
    if f.held_by.startswith(links.TEXT):
        return f.held_by[len(links.TEXT):]
    held = session.view("links").get(f.held_by) if f.held_by else None
    if held is not None:
        return str(held["name"])
    source = str(f.source)
    if source.startswith(RACE):
        return tr("ns.hero.source.race", name=ch.race_name or source[len(RACE):])
    if source.startswith(CLASS):
        name = ch.class_info.name if ch.class_info is not None and ch.class_info.name else source[len(CLASS):]
        return tr("ns.hero.source.class", name=name, n=max(1, int(f.class_level or 1)))
    if source == gd.OWN:
        return tr("ns.hero.source.own")
    if f.cost:
        return tr("ns.hero.source.training", n=f.cost)
    return tr("ns.hero.source.editor")
