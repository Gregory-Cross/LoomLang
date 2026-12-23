"""The writer of the subject record against programs resolved by hand. python -B a2_record.py

`integration/p2_oracles.py` has the programs, their trees and, for most, a twin that differs in one written name. It was written
for the verifier, by another author than a2_subject.py. The framing below is this file's own. No build, no slot.
"""
import copy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "integration"), str(HERE.parent / "machine")]
import a2_subject
import p2_oracles

POOL = {"n": 5, "m": 7, "z": 0}
PROFILES = {"P2-1": "a2-tuple-pair", "P2-2": "a3b-pair"}
# The writer resolves names and looks for no other fault of a document (page, end of Encoding). These are for the reader.
FOR_THE_READER = {"a site named as a parameter", "a site named entry", "a name with a dot", "two parameters of one name",
                  "an entry with two parameters", "an entry with rules"}


def framed(x):
    if isinstance(x, (list, tuple)):
        return "L%d:" % len(x) + "".join(map(framed, x))
    return "A%d:%s" % (len(str(x).encode()), x)


def start(version, declarations, entry, definitions):
    more = dict(builtin_pool=[]) if version == "P2-2" else {}
    return dict(admissions=dict(h="n"), batch="X", start="X", grant={}, offered=["h"], selection=["d", "s", 1], pool=POOL, **more,
                context=dict(admission="A", admission_map="M", build="B", program="P", export="b", scope="serial-root",
                             schedule="no-external-interruption", descriptors=dict(canonical="K0", hash="H0", profile=PROFILES[version])),
                declarations=declarations if version == "P2-2" else {}, program=dict(entry=entry, definitions=definitions))


def by_hand(version, declarations, tree):
    """The record around a tree that was resolved by hand."""
    entry, definitions = tree
    new = version == "P2-2"
    rows = [(name, parameters, form if new else form[1], sites) for name, parameters, form, sites in definitions]
    literals = [(f, s, node[1]) for f, d in enumerate(definitions) for s, (_, node) in enumerate(d[3]) if node[0] == "literal"]
    table = [(label, ("natural", n)) for label, n in POOL.items() if label in {x for _, _, x in literals}]
    profile = PROFILES[version]
    return framed([version, framed(["P", entry, rows]), *([declarations] if new else []), literals, table, profile, "B",
                   [("canonical", "K0"), ("hash", "H0"), ("profile", profile)], ("A", "M"), [("h", "n")]]).encode()


def changed(x, path, new):
    """x with one place replaced, in lists, tuples and dictionaries."""
    if not path:
        return new
    y = dict(x) if isinstance(x, dict) else list(x)
    y[path[0]] = changed(x[path[0]], path[1:], new)
    return tuple(y) if isinstance(x, tuple) else y


def main():
    good, bad = 0, []
    for name, versions, declarations, _, entry, definitions, tree, _, twin in p2_oracles.TREES:
        for version in versions:
            cases = [(name, entry, definitions, tree)]
            if twin:
                where, what, place, node, _ = twin
                other = (what, definitions) if not where else (entry, changed(copy.deepcopy(definitions), where, what))
                cases.append((name + ", twin", *other, changed(tree, place, node)))
            seen = []
            for case, e, d, t in cases:
                try:
                    seen.append(a2_subject.record(start(version, declarations, e, d)))
                except (ValueError, KeyError) as fault:
                    seen.append(str(fault))
                if seen[-1] == by_hand(version, declarations, t):
                    good += 1
                else:
                    bad.append([version, case, str(seen[-1])[:200]])
            if len(set(seen)) != len(cases):
                bad.append([version, name, "the twin has the same record"])
    refused = 0
    for name, versions, definitions in p2_oracles.REFUSED:
        for version in versions:
            try:
                a2_subject.record(start(version, [["a", 2]], "d", definitions))
                took = True
            except (ValueError, KeyError):
                took = False
            refused += not took
            if took != (name in FOR_THE_READER):
                bad.append([version, name, "accepted" if took else "refused"])
    print(json.dumps(dict(records=good, refused=refused, left_to_the_reader=len(FOR_THE_READER), bad=bad)))
    return int(bool(bad) or not good or not refused)


if __name__ == "__main__":
    sys.exit(main())
