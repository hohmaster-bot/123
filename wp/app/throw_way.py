"""One setting for a throw (package 94 B.12): "Throws: copy / throw into Roll20", for everything. It is kept in the two settings of
before (roll_target, roll_button_copies), so both old values are read and every older version still understands the file:
COPY = the text into the clipboard, ROLL20 = also into the chat, COUNT = the button of an attack only counts it (the former
"the attack button copies the roll" switched off). Without Qt."""
TARGET, COPIES = "roll_target", "roll_button_copies"
WAYS = COPY, ROLL20, COUNT = "copy", "roll20", "count"


def now(session):
    if session.setting(TARGET) == ROLL20:
        return ROLL20
    return COPY if session.setting(COPIES) else COUNT


def fields(way):
    """What a choice writes: ((setting, value), ...)."""
    return (TARGET, ROLL20 if way == ROLL20 else COPY), (COPIES, way != COUNT)


def copies(session):
    """Does the button of an attack put its roll somewhere."""
    return now(session) != COUNT
