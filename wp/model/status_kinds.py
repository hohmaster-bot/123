"""The source kind of a status (package 72, owner 2026-12-17, closes Q457: the filter of the status list is BY SOURCE
KIND, not short / long). RULES/buffs.md "Filters and colours".

kind_of(ch, st) -> one of KINDS. Where it comes from, in this order:
1. the source ref the status carries (D-SRC: class:<id>, race:<id>, feat:<id>, item:<id>, spell:<id>, quirk:<id>,
   template:<id>, training:<id>, mechanics:<id>); a feat tells race / class / stance / own ability by its own record;
2. the kind written on the status (Status.source_kind: a catalog entry says "basic", "spell", "class" ...);
3. a consumable of the sheet that switches it on -> item;
4. a status taken from the shipped catalog before the field existed -> the kind of the shipped entry;
5. made by the player (no source, or an entry of the player's own catalog) -> own.
OTHER is only a shipped entry that says nothing. entry_kind(entry, shipped) is the same for a catalog entry.
BASIC and OWN are the two separate tabs ("Bazovye", "Svoi"); SOURCE_KINDS are the filter values in their shown order;
present(kinds) keeps the order and shows only the kinds that have statuses right now. No Qt, nothing computed.
"""
CLASS, RACE, ITEM, FEAT, STANCE, SPELL, ABILITY = "class", "race", "item", "feat", "stance", "spells", "ability"
QUIRK, INJURY, TRAINING, TEMPLATE, MECHANICS, OTHER = ("quirk", "injury", "training", "template", "mechanics", "other")
BASIC, OWN = "basic", "own"
SOURCE_KINDS = (CLASS, RACE, ITEM, FEAT, STANCE, SPELL, ABILITY, QUIRK, INJURY, TRAINING, TEMPLATE, MECHANICS, OTHER)
TABS = (OWN, BASIC)                    # always offered, with statuses or without
KINDS = SOURCE_KINDS + TABS
PREFIXES = {"spell:": SPELL, "class:": CLASS, "race:": RACE, "quirk:": QUIRK, "item:": ITEM, "template:": TEMPLATE,
            "training:": TRAINING, "mechanics:": MECHANICS, "injury:": INJURY}
FEAT_REF, CATALOG = "feat:", "catalog:"
TONES = GOOD, BAD, NEUTRAL = ("good", "bad", "neutral")
WORDS = {"spell": SPELL}               # the catalog word of a kind whose filter id differs


def _word(text):
    k = WORDS.get(str(text or ""), str(text or ""))
    return k if k in KINDS else ""


def _feat(ch, fid):
    f = next((x for x in ch.feats if x.fid == fid), None)
    if f is None:
        return FEAT
    if f.is_stance:
        return STANCE
    src = str(f.source or "")
    if src == OWN:
        return ABILITY
    return next((k for p, k in PREFIXES.items() if src.startswith(p)), FEAT)


def shipped_kind(aid):
    """The kind of a shipped status entry, None when there is no such shipped entry."""
    from wp.model import aftermath
    e = aftermath.catalog_entry(aid) if aid else None
    return None if e is None else entry_kind(e)


def entry_kind(entry, shipped=True):
    """The kind of a catalog entry: the one it says; nothing said: a shipped one is OTHER, the player's own is OWN."""
    return _word(entry.get("source_kind")) or (OTHER if shipped and not entry.get("own_source") else OWN)


def kind_of(ch, st):
    src = str(st.source or "")
    got = next((k for p, k in PREFIXES.items() if src.startswith(p)), "")
    if not got and src.startswith(FEAT_REF):
        got = _feat(ch, src[len(FEAT_REF):])
    got = got or _word(st.source_kind)
    if got:
        return got
    if any(it.on_use_status == st.sid for it in ch.items):
        return ITEM
    if src.startswith(CATALOG):
        return shipped_kind(src[len(CATALOG):]) or OWN
    return OWN


def _tone(said, kind, strike, stance):
    """Good, bad or neutral (package 100, Q712): what is written on it, else a buff is good, a debuff or a condition is bad; a stance, a
    switch of the damage and a plain timer are neutral."""
    if said in TONES:
        return said
    return NEUTRAL if strike or stance else {"buff": GOOD, "debuff": BAD}.get(kind, NEUTRAL)


def tone_of(ch, st):
    """A status taken before the field existed asks its shipped entry."""
    said, src = st.tone, str(st.source or "")
    if not said and src.startswith(CATALOG):
        from wp.model import aftermath
        said = (aftermath.catalog_entry(src[len(CATALOG):]) or {}).get("tone", "")
    return _tone(said, st.kind, st.strike, kind_of(ch, st) == STANCE)


def present(kinds):
    """The source kinds of these statuses in the shown order (the filter shows only what there is)."""
    have = set(kinds)
    return tuple(k for k in SOURCE_KINDS if k in have)
