"""The layout profile over the layout spec (package 70, stage 4). The spec (layout_spec.json) says which block stands in
which column for a window width; the profile of the player (the layout editor) says what is different from the SHIPPED
profile: a hidden block, another column, another order, another size. A profile that changes nothing gives the spec as
it is, and a profile of an older version of the program keeps only what the player really changed. Pure data, no Qt.

merge(panels, shipped) -> the items: every shipped one, with the player's fields over it, then the player's own ones.
changes(items, shipped) -> {panel: {"dock", "y", "size"}}: only what differs (the header and the strip stay in their place).
tree(body, changes, home) -> the body of a breakpoint with the changes: ids of the spec, {"row" / "col" / "switch"}."""
COLUMNS = ("left", "center", "right")
FOOT = "foot"


def merge(panels, shipped):
    own = {i.get("id", i.get("panel")): dict(i) for i in panels}
    out = []
    for d in shipped:
        iid = d.get("id", d.get("panel"))
        out.append(dict(d, **own.pop(iid, {})))
    return out + list(own.values())


def changes(items, shipped, foot=False):
    """foot = the new screen: a block of the row under the columns may be moved into a column."""
    home = {i.get("id", i.get("panel")): i for i in shipped}
    out = {}
    for it in items:
        iid = it.get("id", it.get("panel"))
        d = home.get(iid)
        if d is None:
            out[iid] = {"dock": it.get("dock"), "y": _y(it), "size": tuple(it.get("size") or ())}
            continue
        if d.get("dock") not in COLUMNS and not (foot and d.get("dock") == FOOT):
            continue
        diff = {}
        if it.get("dock") != d.get("dock") and it.get("dock") in COLUMNS:
            diff["dock"] = it["dock"]
        if _y(it) != _y(d):
            diff["y"] = _y(it)
        if list(it.get("size") or ()) != list(d.get("size") or ()):
            diff["size"] = tuple(it["size"])
        if diff:
            out[iid] = diff
    return out


def _y(item):
    return int((tuple(item.get("position") or (0, 0)) + (0, 0))[1])


def leaves(node):
    if isinstance(node, str):
        return (node,)
    return tuple(x for k in ("row", "col", "switch") for n in node.get(k, ()) for x in leaves(n))


def without(node, gone):
    """The node without some blocks; None when nothing is left."""
    if isinstance(node, str):
        return None if node in gone else node
    out = dict(node)
    for k in ("row", "col", "switch"):
        if k in node:
            out[k] = [x for x in (without(n, gone) for n in node[k]) if x is not None]
            if not out[k]:
                return None
            if k == "switch" and len(out[k]) == 1:
                return out[k][0]
    return out


def tree(body, changed, home):
    """changed = {spec id: changes of merge}; home = {spec id: (dock, y)} of the shipped profile."""
    cols = []
    for dock, node in zip(COLUMNS, body["row"]):
        cols.append({"id": dock, "stretch": 0 if isinstance(node, str) else node.get("stretch", 1),
                     "col": [node] if isinstance(node, str) else list(node["col"])})
    moved = {b: c["dock"] for b, c in changed.items() if c.get("dock") in COLUMNS}
    for col in cols:
        col["col"] = [x for x in (without(n, moved) for n in col["col"]) if x is not None]
        col["col"] += [b for b, dock in moved.items() if dock == col["id"]]

    def place(dock, node):
        """(belongs to this column, y) of a node by the profile."""
        b = leaves(node)[0]
        at, y = home.get(b, (dock, 0))
        return changed.get(b, {}).get("dock", at) == dock, changed.get(b, {}).get("y", y)

    for col in cols:
        nodes = col["col"]
        if not any("y" in changed.get(b, {}) or b in moved for n in nodes for b in leaves(n)):
            continue
        own = [i for i, n in enumerate(nodes) if place(col["id"], n)[0]]        # a visitor of the spec keeps its place
        order = sorted((nodes[i] for i in own), key=lambda n: place(col["id"], n)[1])
        for i, n in zip(own, order):
            nodes[i] = n
    return {"row": [c for c in cols if c["col"]]}
