"""The sizes of the resource bars by group (package 75 B2, owner: every bar one readable thickness, HP the reference; the
player changes the thickness of a group in the editor mode). Qt-free; the setting resource_size, a part of the design
profile of the character.

GROUPS: HP, balance / energy, spirit, mana, the class resources ("pool"), the group "Uchyot" ("account").
size(session, group) -> (width, thickness) at 100 %; changed(session, group, axis, value) -> the new value of the setting,
or None when it is the same."""
from wp.settings import schema

SETTING = "resource_size"
HP, BALANCE, SPIRIT, MANA, POOL, ACCOUNT = GROUPS = ("hp", "balance", "spirit", "mana", "pool", "account")
W, H = 0, 1
LABELS = dict({g: "resource." + g for g in GROUPS}, account="account.title")


def all_sizes(session):
    out = {k: tuple(v) for k, v in schema.KEYS[SETTING]["default"].items()}
    return dict(out, **{k: tuple(v) for k, v in dict(session.setting(SETTING)).items()})


def size(session, group):
    sizes = all_sizes(session)
    return sizes.get(group) or sizes[POOL]


def changed(session, group, axis, value):
    sizes = {k: list(v) for k, v in all_sizes(session).items()}
    if sizes[group][axis] == int(value):
        return None
    sizes[group][axis] = int(value)
    return sizes
