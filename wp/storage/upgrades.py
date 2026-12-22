"""THE ONE PLACE where a file of an older format is changed into the present one (package 80, ARCH/compat.md). The
loaders run the steps on the plain JSON BEFORE it is decoded, one after another; the file on the disk changes only
with the next save. Nothing else in the program converts.

STEPS = {kind: {from version: function(plain data) -> plain data}}. A step gets the whole data of the file and returns
the data of the next version; the number is raised here. Empty until a format changes: adding a field with a default
needs no step."""

# the number of the format inside the data: character files "version", catalog / settings files and codes "format"
KEY = {"character": "version", "catalog": "format", "settings": "format", "code": "format"}
STEPS = {kind: {} for kind in KEY}


def run(kind, data):
    """The data after every step there is for it; what is not a dict is returned as it is."""
    if not isinstance(data, dict):
        return data
    at, done = data.get(KEY[kind], 1), set()
    while isinstance(at, int) and at not in done and at in STEPS[kind]:
        done.add(at)
        data = dict(STEPS[kind][at](dict(data)))
        at += 1
        data[KEY[kind]] = at
    return data
