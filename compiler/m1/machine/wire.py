"""Construct the two transport bindings without consulting expected output."""
import json
from image import frontier, MAX_STATES, agree, bound, digest, read_json, require


def binding(data):
    return {"bytes": len(data), "sha256": digest(data)}


def exact_doc(raw, reserved=()):
    bound(len(raw), 8_000_000, "document bytes")
    # JSON syntax establishes the node stream. Preserve object member order and
    # duplicates so a later duplicate cannot pre-empt an earlier admitted node.
    class Members(list):
        pass

    value = read_json(raw, object_pairs_hook=Members)
    root = []
    duplicate = None

    def children(raw_item, path, out):
        if isinstance(raw_item, (Members, dict)):
            pairs = raw_item.items() if isinstance(raw_item, dict) else raw_item
            for key, child in pairs:
                child_path = path+"/"+key.replace("~", "~0").replace("/", "~1")
                yield child, child_path, out, key
        else:
            for index, child in enumerate(raw_item):
                yield child, path+"/"+str(index), out, index

    def nodes():
        nonlocal duplicate
        stack = [iter(((value, "", root, 0),))]
        while stack:
            try:
                raw_item, path, parent, key = next(stack[-1])
            except StopIteration:
                stack.pop()
                continue
            item = {} if isinstance(raw_item, (Members, dict)) else [] if isinstance(raw_item, list) else raw_item
            duplicate = key if isinstance(parent, dict) and key in parent else None
            yield item, path
            if isinstance(parent, dict):
                parent[key] = item
            else:
                parent.append(item)
            if isinstance(raw_item, (dict, list)):
                stack.append(children(raw_item, path, item))

    for item, path in frontier(nodes(), MAX_STATES, "JSON nodes"):
        if duplicate is not None:
            require(False, "duplicate JSON member", member=duplicate)
        if path in reserved:
            require(False, "reserved original input field", field=path)
        if path == "":
            require(isinstance(item, dict), "top-level input object")
        if isinstance(item, (dict, list)):
            continue
        if type(item) is int:
            require(item >= 0, "expected exact decimal natural", field=path)
        else:
            require(item is None or isinstance(item, (bool, str)), "unsupported non-integral JSON number", field=path)
    return root[0]


def m1_offer(original, subject, observer):
    require(observer in {"ordinary", "linked-exact"}, "unknown observer")
    doc = exact_doc(original, ("/format", "/subject", "/observer"))
    expected = exact_doc(subject)
    require("program" in doc and "program" in expected, "missing source program")
    def pairs(actual, wanted, path):
        if isinstance(actual, list):
            for index, (left, right) in enumerate(zip(actual, wanted)):
                yield left, right, path+"/"+str(index)
            common = min(len(actual), len(wanted))
            if len(actual) != len(wanted):
                agree(common + int(len(actual) > common), common + int(len(wanted) > common),
                      "document/image program", field=path+"/"+str(common))
        else:
            for key in sorted(actual.keys() | wanted.keys()):
                child = path+"/"+key.replace("~", "~0").replace("/", "~1")
                agree(key in actual, key in wanted, "document/image program", field=child)
                yield actual[key], wanted[key], child

    pending = [iter(((doc["program"], expected["program"], "/program"),))]
    while pending:
        try:
            actual, wanted, path = next(pending[-1])
        except StopIteration:
            pending.pop()
            continue
        if type(actual) is not type(wanted):
            agree(type(actual).__name__, type(wanted).__name__, "document/image program", field=path)
        if isinstance(actual, (list, dict)):
            pending.append(pairs(actual, wanted, path))
        else:
            agree(actual, wanted, "document/image program", field=path)
    wire = {k: v for k, v in doc.items() if k != "program"}
    wire.update(format="M1-offer-1", subject=digest(subject), observer=observer)
    data = json.dumps(wire, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")+b"\n"
    bound(len(data), 8_000_000, "native stdin")
    return data, {"original_document": binding(original), "subject": binding(subject),
                 "observer": observer, "child_stdin": binding(data)}
