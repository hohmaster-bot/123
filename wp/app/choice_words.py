"""What the player chose for an ability, in words and never as an id (queue task 65), without Qt."""
from wp.app import creation_view
from wp.model import ability_choice as ach


def said(session, f):
    if f.choice_kind == ach.GROUP:
        from wp.app import mastery_data
        return mastery_data.group_name(session, f.choice)
    if f.choice_kind == ach.STAT:
        return session.tr("stat." + f.choice)
    return session.tr(creation_view.list_word(f.choice)) if f.choice_kind == ach.LIST else ach.said(session.character, f)
