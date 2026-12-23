"""Judge records by table.py: exactly the listed members, each with its form, in the order of their bytes, compact.

judge(lines) raises Fault, or returns what it met: (table, variant, member, present) with counts. Used by ../cases/make_cases.py.
"""
import collections
import json
import re
import sys

sys.dont_write_bytecode = True
from table import TABLES

T = {i: b for i, _, _, b in TABLES}
T["supplier"] = {"paid": T["paid_event"], "bare": T["origin"]}
T["branch_binding"] = T["source"]["local, of a branch"]
T["rule_binding"] = T["source"]["local, of a rule"]
T["publication"] = T["stage"]
STAGED = {k: sorted(v + [("phase", "", "=Stage", "")], key=lambda r: r[0].encode()) for k, v in T["stage"].items()}
T["fragment"] = dict({"Quote " + k: v for k, v in T["fragment-quote"].items()}, **{"Stage " + k: v for k, v in STAGED.items()}, **T["fragment-check"], SizePass=T["fragment-size"], Commit=T["fragment-commit"])
COMMON = [(m, "", f, "") for m, f in (("activation", "number"), ("available", "pair"), ("batch", "text"), ("committed_prefix", "number"), ("definition", "text"), ("kind", "=private-structure"),
                                     ("observer", "text"), ("occurrence", "text"), ("site", "text"), ("start", "text"), ("start_context", "@start_context"), ("transition", "text"))]
T["private-structure"] = {k: v + COMMON for k, v in T["private-structure"].items()}


class Fault(Exception):
    pass


def number(v): return isinstance(v, int) and not isinstance(v, bool) and v >= 0
def name(v): return isinstance(v, str) or v in (["canonical", "natural-zero"], ["builtin", "empty-tuple"], ["builtin", "none"]) or isinstance(v, list) and len(v) == 2 and v[0] == "formed" and number(v[1]) and v[1] > 0


SIMPLE = {"number": number, "pair": lambda v: isinstance(v, list) and len(v) == 2 and all(map(number, v)), "reference": name, "text": lambda v: isinstance(v, str), "truth": lambda v: isinstance(v, bool),
          "null": lambda v: v is None, "[]": lambda v: v == [], "{}": lambda v: v == {}, "map": lambda v: isinstance(v, dict), "any": lambda v: v is not None, "zero": lambda v: v == ["canonical", "natural-zero"]}
SIMPLE["@requested"] = SIMPLE["@deficits"] = lambda v: isinstance(v, list) and len(v) == 2 and all(x is None or number(x) for x in v)


def fits(v, form, met):
    """None if v has the form, else why not."""
    why = []
    for f in form.split(" or "):
        if f.startswith("list of "):
            if isinstance(v, list):
                bad = [x for x in (fits(e, f[8:], met) for e in v) if x]
                if not bad:
                    return None
                why.append(bad[0])
        elif f.startswith("="):
            if v == f[1:]:
                return None
        elif f in SIMPLE:
            if SIMPLE[f](v):
                return None
        elif isinstance(v, dict):
            bad = item(v, f[1:], met)
            if not bad:
                return None
            why.append(bad)
    return why[-1] if why else "%s is no %s" % (json.dumps(v, ensure_ascii=False)[:80], form)


def item(v, table, met):
    body, why = T[table], None
    for variant, rows in body.items() if isinstance(body, dict) else [("", body)]:
        here = collections.Counter()
        known, must = {r[0]: r[2] for r in rows}, {r[0] for r in rows if not r[1]}
        if set(v) - set(known) or must - set(v):
            why = why or "%s: extra %s, missing %s" % (table, sorted(set(v) - set(known)), sorted(must - set(v)))
            continue
        bad = next((m + ": " + x for m, x in ((m, fits(v[m], known[m], here)) for m in v) if x), None)
        if bad:
            why = bad
            continue
        for r in rows:
            here[table, variant, r[0], r[0] in v] += 1
        met.update(here)
        return None
    return why


def pairs(found):
    names = [k for k, _ in found]
    if names != sorted(names, key=str.encode) or len(set(names)) != len(names):
        raise Fault("order of members %s" % names)
    return dict(found)


def judge(lines):
    met = collections.Counter()
    for n, line in enumerate(lines, 1):
        v = json.loads(line, object_pairs_hook=pairs)
        if json.dumps(v, separators=(",", ":"), ensure_ascii=False) != line:
            raise Fault("line %d is not compact" % n)
        if v.get("kind") not in ("private-event", "private-structure", "public-projection", "pre-entry"):
            raise Fault("line %d has no kind" % n)
        if v["kind"] == "private-structure" and set(v) - {r[0] for r in T["private-structure"].get(v.get("transition"), [])}:
            raise Fault("line %d: members of another transition" % n)
        why = item(v, v["kind"], met)
        if why:
            raise Fault("line %d: %s" % (n, why))
    return met


def unmet(met):
    """Rows of the table that no record had, and members with a condition that were never absent."""
    out = []
    for table, body in T.items():
        if table == "publication" or table == "stage" or table.startswith("fragment-"):
            continue                                   # met as part of the table `fragment`
        for variant, rows in body.items() if isinstance(body, dict) else [("", body)]:
            for m, when, _, _ in rows:
                for there in (True, False) if when else (True,):
                    if not met[table, variant, m, there]:
                        out.append("%s%s.%s %s" % (table, " (%s)" % variant if variant else "", m, "present" if there else "absent"))
    return out
