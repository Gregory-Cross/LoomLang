#!/usr/bin/env python3
"""Portable evidence join for the pinned SJ population. Never runs Loom."""
import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

BASE = "928720a550f0a51cc93b88a417163b16562f5a94"
D = "compiler/m2/frozen/A1/addenda/SJ"
NAMES = ("SJ1", "SJ2", "SJ3", "SJ4")
MODES = ("development", "production")
OBS = ("linked-exact", "ordinary")
SOURCE = "compiler/m2/OPEN-ITEM.md"
TABLES = ("KEYS", "CONTROLS", "RECEIPTS", "EDGES", "CHECKS")
PATH = {k: f"{D}/{k}.json" for k in TABLES}
PATH.update({n: f"{D}/starts/{n}.json" for n in NAMES})
NOT_RUN = "NOT RUN. Require distinct image manifest and launch receipt at replay."
BOUND = 64
BYTE_CAP = 131_072


class Refused(ValueError):
    """One failed relation. Prefix is a stable gate name."""


def req(test, gate, detail):
    if not test:
        raise Refused(f"{gate}: {detail}")


def positive(n):
    return type(n) is int and n > 0


def nat(n):
    return type(n) is int and n >= 0


def digest(s):
    return (type(s) is str and len(s) == 64
            and all(c in "0123456789abcdef" for c in s))


def equal(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is list:
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    if type(a) is dict:
        return set(a) == set(b) and all(equal(a[k], b[k]) for k in a)
    return a == b


def keys(o, names, gate):
    req(type(o) is dict and set(o) == set(names), gate, "missing or extra field")


def records(v, gate):
    req(type(v) is list, gate, "not a list")
    req(len(v) <= BOUND, "CAPPED", f"{gate} exceeds {BOUND} records")
    return v


def no_duplicate(pairs):
    req(len(pairs) <= BOUND, "CAPPED", "JSON object exceeds 64 entries")
    out = {}
    for k, v in pairs:
        req(k not in out, "JSON.duplicate-key", repr(k))
        out[k] = v
    return out


def forbidden_number(x):
    raise Refused(f"JSON.exact: unexpected numeric token {x!r}")


def parse(b):
    return json.loads(b.decode("utf-8"), object_pairs_hook=no_duplicate,
                      parse_constant=forbidden_number, parse_float=forbidden_number)


def read(p):
    with p.open("rb") as f:
        b = f.read(BYTE_CAP + 1)
    req(len(b) <= BYTE_CAP, "CAPPED", "input bytes exceed 131072")
    return b


def load(root, manifest):
    keys(manifest, ("commit", "inputs", "routing"), "INPUT_BINDINGS.shape")
    req(manifest["commit"] == BASE, "INPUT_BINDINGS.pin", BASE)
    expected = manifest["inputs"]
    keys(expected, tuple(PATH.values()) + (SOURCE,), "INPUT_BINDINGS.population")
    raw = {}
    for path in expected:
        b = read(root / path)
        req(digest(expected[path]) and hashlib.sha256(b).hexdigest() == expected[path],
            "INPUT_BINDINGS.sha256", path)
        raw[path] = b
    docs = {k: parse(raw[p]) for k, p in PATH.items()}
    start_bytes = {
        k: {"bytes": len(raw[PATH[k]]), "path": f"starts/{k}.json",
            "sha256": hashlib.sha256(raw[PATH[k]]).hexdigest()} for k in NAMES
    }
    return docs, start_bytes


def json_index(seq, gate):
    out = {}
    for row in records(seq, gate):
        req(type(row) is dict and type(row.get("receipt")) is str,
            gate + ".shape", "row has no receipt string")
        key = row["receipt"]
        req(key not in out, gate + ".duplicate", key)
        out[key] = row
    return out


def image_stamp(mode, name, work):
    return f"{mode} unplanted on {name} W={work}"


def config(mode):
    dev = mode == "development"
    return {"holder_activation_check": True,
            "name": "V1 development" if dev else "production settings",
            "optional_reconciliation_at_O8": False,
            "optional_reconciliation_at_exit": False,
            "required_development_checks": dev}


def meta(entry, gate):
    keys(entry, ("bytes", "path", "sha256"), gate)
    req(nat(entry["bytes"]) and type(entry["path"]) is str and entry["path"]
        and digest(entry["sha256"]), gate, "invalid byte/label/hash tuple")


def verify(docs, start_bytes):
    selections = {}
    grants = {}
    for start in NAMES:
        v = docs[start]
        req(type(v) is dict and v.get("start") == start and v.get("batch") == "B3",
            "START.identity", start)
        keys(v["grant"], ("W", "C"), "START.grant")
        req(all(nat(v["grant"][x]) for x in ("W", "C")), "START.grant", start)
        s = records(v["selection"], "START.selection")
        req(len(s) == 3 and type(s[0]) is str and type(s[1]) is str and positive(s[2])
            and s[1] in v["program"]["definitions"][s[0]]["sites"],
            "START.selection", start)
        selections[start] = s
        grants[start] = v["grant"]
    req(len({s["sha256"] for s in start_bytes.values()}) == len(NAMES),
        "START.digests", "duplicate start bytes")

    kdoc = docs["KEYS"]
    keys(kdoc, (f"B3/generated/{m}" for m in MODES), "KEYS.partition")
    ordered = {}
    for mode in MODES:
        km = kdoc[f"B3/generated/{mode}"]
        keys(km, ("count", "source", "emitted"), "KEYS.mode-shape")
        goal = [[f"B3/{s}", None, f"healthy/{s}", o, mode] for s in NAMES for o in OBS]
        req(type(km["count"]) is int and km["count"] == len(goal),
            "KEYS.count", mode)
        for field in ("source", "emitted"):
            for key in records(km[field], f"KEYS.{field}"):
                req(type(key) is list and len(key) == 5
                    and all(type(key[i]) is str for i in (0, 2, 3, 4))
                    and key[1] is None, "KEYS.null-tuple", field)
        req(equal(km["source"], goal), "KEYS.source-order", mode)
        req(equal(km["emitted"], km["source"]), "KEYS.emitted-join", mode)
        for i, (fixture, reading, variant, observer, mode) in enumerate(goal):
            rid = f"{variant}/{observer}/{mode}"
            ordered[rid] = (fixture, reading, variant, observer, mode, i)

    keys(docs["CONTROLS"], ("claim", "rows"), "CONTROLS.shape")
    controls = json_index(docs["CONTROLS"]["rows"], "CONTROLS")
    receipts = docs["RECEIPTS"]
    keys(docs["EDGES"], ("edges", "reach"), "EDGES.shape")
    req(records(docs["EDGES"]["edges"], "EDGES.edges") == [],
        "EDGES.edges", "expected no edge rows, independently of reach")
    reaches = json_index(docs["EDGES"]["reach"], "EDGES.reach")
    for name, rel in (("CONTROLS", controls), ("RECEIPTS", receipts), ("EDGES.reach", reaches)):
        keys(rel, ordered, name + ".population")
    checks = docs["CHECKS"]
    req(type(checks.get("rows")) is int and checks["rows"] == len(ordered),
        "CHECKS.population", "reference metadata is not the Batch C population")
    req(checks["scope"].startswith("Regular OCaml reference only.") and checks["status"] == "PASS",
        "CHECKS.scope", "historical reference-only metadata expected")

    rkeys = ("build_mode", "claim", "compiled_receipt", "configuration", "edition",
             "emitted_offer", "fixture_key", "hook", "image_binding", "observer",
             "profile", "reading", "reference_image", "reference_purchases",
             "source", "stream", "subject", "variant")
    fixed = {}
    observation = {}
    purchased = set()
    result = []
    for rid, (fixture, reading, variant, observer, mode, i) in ordered.items():
        c, r, e = controls[rid], receipts[rid], reaches[rid]
        s = fixture.split("/")[1]
        keys(r, rkeys, "RECEIPTS.shape")
        for row in (c, r):
            req(equal([row["fixture_key"], row["reading"], row["variant"],
                       row["observer"], row["build_mode"]],
                      [fixture, reading, variant, observer, mode]),
                "JOIN.identity", rid)
            req(equal(row["source"], start_bytes[s]), "JOIN.source-digest", rid)
            req(equal(row["configuration"], config(mode)), "JOIN.configuration", rid)
        req(c["start"] == c["control"] == s and c["suite"] == "B3/generated"
            and c["first_piece"] == "A-1c" and c["profile"] == "b3-pair",
            "CONTROLS.scope", rid)
        req(c["hook"] == {"expected": [], "kind": "none", "observation_point": None}
            and c["AG_sensitive"] is False and c["internal_fault"] is None,
            "CONTROLS.unplanted", rid)
        req(r["compiled_receipt"] == NOT_RUN, "RECEIPTS.compiled-NOT-RUN", rid)
        for field in rkeys:
            if field not in ("claim", "compiled_receipt"):
                req(equal(c[field], r[field]), "RECEIPTS.mirror", f"{rid} {field}")

        for f in ("emitted_offer", "stream", "subject"):
            meta(c[f], "CONTROLS." + f)
        for f in ("edition", "reference_image"):
            req(digest(c[f]), "CONTROLS.hash-metadata", rid)
        b = c["image_binding"]
        keys(b, ("builder", "calculated_T", "capacity_override", "checks", "image",
                 "manifest_required_at_replay", "mode", "recipe", "subject_digest"),
             "RECEIPTS.image-shape")
        want_image = image_stamp(mode, s, grants[s]["W"])
        req(b["mode"] == mode and b["recipe"] == variant and b["image"] == c["image"] == want_image
            and b["manifest_required_at_replay"] is True and b["capacity_override"] is None
            and b["subject_digest"] == c["subject"]["sha256"]
            and all(type(b[k]) is str and b[k] for k in ("builder", "calculated_T", "checks")),
            "RECEIPTS.image-binding", rid)

        p = records(r["reference_purchases"], "RECEIPTS.purchases")
        req(len(p) == 2, "RECEIPTS.purchase-count", rid)
        for j, purchase in enumerate(p, 1):
            keys(purchase, ("expected_sha256", "receipt_sha256", "stream_sha256", "path"),
                 "RECEIPTS.purchase-shape")
            req(all(digest(purchase[field]) for field in ("expected_sha256", "receipt_sha256",
                                                           "stream_sha256")),
                "RECEIPTS.purchase-digest", rid)
            # Strings are labels only; no operation on a referenced file.
            req(purchase["path"] == f"raw/{mode}{j}/{s}-{observer}"
                and purchase["receipt_sha256"] not in purchased,
                "RECEIPTS.purchase-identity", rid)
            purchased.add(purchase["receipt_sha256"])
            req(purchase["expected_sha256"] == r["stream"]["sha256"],
                "RECEIPTS.expected-stream", rid)
        req(p[0]["stream_sha256"] == p[1]["stream_sha256"],
            "RECEIPTS.raw-repeat", rid)
        # In this frozen packet only, SJ4 separates raw purchases and expected stream.
        req((p[0]["stream_sha256"] == r["stream"]["sha256"]) == (s != "SJ4"),
            "RECEIPTS.raw-versus-expected", rid)

        keys(e, ("path", "points", "receipt", "source"), "EDGES.reach-shape")
        req(equal(e["source"], p[0]), "EDGES.purchase-join", rid)
        pts = records(e["points"], "EDGES.points")
        req(len(pts) == 1, "EDGES.point-count", rid)
        pt = pts[0]
        keys(pt, ("activation", "depth", "record", "site", "visit"), "EDGES.point-shape")
        req(type(pt["site"]) is str and all(positive(pt[k]) for k in ("activation", "depth", "record", "visit")),
            "EDGES.point-kind", rid)

        stop, last = c["stop"], c["last_expected_commit"]
        for item in (stop, last):
            req(type(item["site"]) is str and positive(item["visit"]) and
                item["site"] == f"{item['definition']}.{item['occurrence']}" and
                item["occurrence"] in docs[s]["program"]["definitions"][item["definition"]]["sites"],
                "CONTROLS.stop-site-kind", rid)
        req(equal([pt["site"], pt["visit"], pt["record"]],
                  [stop["site"], stop["visit"], c["stop_line"]]),
            "EDGES.stop-join", rid)
        req(positive(last["activation"]) and positive(last["commit_ordinal"])
            and last["commit_ordinal"] + 1 == pt["record"],
            "CONTROLS.paid-prefix", rid)
        phase = stop["phase"]
        req(e["path"] == f"staged arguments through {phase} then O9",
            "EDGES.phase", rid)
        if s == "SJ4":
            keys(stop, ("after", "cause", "committed_pair", "committed_prefix", "definition",
                        "occurrence", "outstanding_at_stop", "phase", "scheduled_stage",
                        "site", "visit"), "CONTROLS.host-shape")
            h = c["after_hold"]
            keys(h, ("activation", "after", "callee_commit", "caller", "cause", "depth",
                     "healthy_ordinal", "hold", "new_frame", "release_once", "site", "target",
                     "visit"), "CONTROLS.hold-shape")
            target = docs[s]["program"]["definitions"][stop["definition"]]["sites"][stop["occurrence"]][1]
            req(c["terminal_class"] == "controlled stop" and phase == "HostStop"
                and stop["after"] == "hold" and stop["scheduled_stage"] == "after_full_hold"
                and stop["cause"] == h["cause"] == "stack guard" and h["after"] == "hold"
                and h["callee_commit"] is False and h["new_frame"] is False and h["release_once"] is True
                and equal(h["hold"], [1, 0]) and equal(h["hold"], stop["outstanding_at_stop"])
                and equal(stop["committed_prefix"], last["commit_ordinal"])
                and equal(stop["committed_pair"], [last["commit_ordinal"], 0])
                and last["commit_ordinal"] < grants[s]["W"]
                and equal([h["activation"], h["depth"], h["healthy_ordinal"], h["site"], h["visit"]],
                          [pt["activation"], pt["depth"], pt["record"], pt["site"], pt["visit"]])
                and h["caller"] == stop["definition"] and h["target"] == target,
                "CONTROLS.host-hold", rid)
        else:
            keys(stop, ("axis", "definition", "limiting_scope", "occurrence", "phase",
                        "site", "visit"), "CONTROLS.work-shape")
            req(c["terminal_class"] == "allowance cut" and phase == "WorkCheck"
                and stop["axis"] == "work" and stop["limiting_scope"] == docs[s]["context"]["scope"]
                and c["after_hold"] is None and last["commit_ordinal"] == grants[s]["W"],
                "CONTROLS.work-cut", rid)

        a = c["account"]
        o9 = records(a["O9_frames"], "CONTROLS.O9")
        req(nat(a["O8_jumps"]), "CONTROLS.O8-kind", rid)
        req(all(positive(v) for v in o9), "CONTROLS.O9-kind", rid)
        req(len(o9) == pt["depth"] and o9 and o9[0] == pt["activation"] and
            all(x > y for x, y in zip(o9, o9[1:])), "CONTROLS.O9-order", rid)
        invariant = {"grant": grants[s], "selected_occurrence": selections[s], "reach_point": pt,
                     "terminal_class": c["terminal_class"], "stop": stop,
                     "last_expected_commit": last, "after_hold": c["after_hold"],
                     "O8_jumps": a["O8_jumps"], "O9_activation_ids": o9}
        other = fixed.setdefault(s, invariant)
        for f in invariant:
            req(equal(invariant[f], other[f]), "INVARIANCE." + f, rid)
        observed = [c["emitted_offer"], c["stream"], p[0]["stream_sha256"],
                    c["reference_image"], c["subject"]]
        req(equal(observed, observation.setdefault((s, observer), observed)),
            "INVARIANCE.observer-metadata-by-mode", rid)
        result.append({"receipt": rid, "source_tuple_index_in_mode": i, "key": [fixture, reading, variant, observer, mode],
                       "source_sha256": start_bytes[s]["sha256"], **invariant,
                       "configuration": r["configuration"], "expected_stream_sha256": r["stream"]["sha256"],
                       "raw_reference_stream_sha256": p[0]["stream_sha256"],
                       "compiled_receipt": "NOT RUN"})
    for s in NAMES:
        a, b = (observation[s, o] for o in OBS)
        req(a[0]["sha256"] != b[0]["sha256"] and a[1]["sha256"] != b[1]["sha256"]
            and a[2] != b[2] and a[3:] == b[3:],
            "INVARIANCE.observer-distinction", s)
    return result


def read_path(root, path):
    for key in path:
        root = root[key]
    return root


def change(docs, op, path, value):
    req(len(path) > 0 and path[0] in docs, "FIXTURE.path", repr(path))
    parent = read_path(docs, path[:-1])
    key = path[-1]
    if op == "set":
        parent[key] = value
    elif op == "remove":
        del parent[key]
    elif op == "copy":
        parent[key] = copy.deepcopy(read_path(docs, value))
    elif op == "reverse":
        item = parent[key]
        parent[key] = list(reversed(item)) if type(item) is list else dict(reversed(list(item.items())))
    elif op == "swap":
        other = read_path(docs, value[:-1])
        parent[key], other[value[-1]] = other[value[-1]], parent[key]
    else:
        raise Refused("FIXTURE.operation: unknown")


def suite(docs, start_bytes, fixtures, out):
    canonical = verify(docs, start_bytes)
    assert len(canonical) == 16
    results = [{"name": "pinned", "expected": "ACCEPT", "observed": "ACCEPT", "obligations": len(canonical)}]
    for case in records(fixtures, "FIXTURE.population"):
        mutant = copy.deepcopy(docs)
        for op, path, value in records(case["changes"], "FIXTURE.operations"):
            change(mutant, op, path, value)
        try:
            v = verify(mutant, start_bytes)
            req(equal(v, canonical), "FIXTURE.output-order", case["name"])
        except Refused as exc:
            observed, _, detail = str(exc).partition(": ")
        else:
            observed, detail = "ACCEPT", "same canonical obligations"
        result = {"name": case["name"], "expected": case["expect"],
                  "observed": observed, "detail": detail}
        results.append(result)
        if observed != case["expect"]:
            print(json.dumps(result))
            raise Refused(f"FIXTURE.unexpected: {case['name']}")
    out.write_text(json.dumps({"commit": BASE, "claim": "INFERENCE metadata only",
                               "obligations": canonical}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"tests": results}, indent=2))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source_root", type=Path)
    cli.add_argument("manifest", type=Path)
    cli.add_argument("fixtures", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    d, starts = load(args.source_root, parse(read(args.manifest)))
    suite(d, starts, parse(read(args.fixtures)), args.output)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, OSError, KeyError, IndexError, RecursionError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        sys.exit(1)
