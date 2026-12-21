#!/usr/bin/env python3
"""Card 0099: public metadata extraction and a bounded synthetic detector model.

No project imports. Only the four specified public files are read. Embedded
paths, SHA-256 values and byte counts are copied as labels, never resolved.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import sys
from datetime import datetime, timezone

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
INPUTS = {
    "compiler/m2/OPEN-ITEM.md": "6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a",
    "compiler/m2/a1_compare.py": "a5abcb695accb5b2fb572d167c256b466272b2d0e619bd69933f36c04b89acbb",
    "compiler/m2/machine/a1_emit.py": "1ccec24e65d4abb0526a8de397d1f929039580eca2f97acc455660460418b4c1",
    "compiler/m2/frozen/A1/batch-A/CONTROLS.json": "fcb95d145b5ea89b919560af16205bf7e04f034030f0bb1ed1e3207658d17a73",
}
TABLE = next(reversed(INPUTS))
KINDS = (("A4", "AW01"), ("A5", "AW13"), ("A6", "AG03"),
         ("A6", "AW14"), ("A7", "MR"), ("A8", "IX0a"), ("A9", "AG01"))
OBSERVERS = ("ordinary", "linked-exact")
META = ("ordinal", "fixture_key", "control", "observer", "start", "variant",
        "reading", "profile", "first_detector_phase", "comparison",
        "terminal_class", "source", "stream")
PHASE = {"A5": "WorkCheck", "A6": "ConstructionCheck",
         "A7": "pre-entry", "A8": "reader"}
NEW_AXIS = {"A5": "construction", "A6": "work"}
PRE_FIELDS = (
    "activation", "balances_before", "batch", "committed_prefix_before",
    "definition", "event", "initial", "kind", "observer", "occurrence",
    "pending_arguments", "pending_primitives", "reading", "request_prefix",
    "source", "start", "start_context", "trail_prefix",
)
RULES = {
    "A5": {
        "phase": "WorkCheck", "field": "terminal.stop.axis",
        "select": "First add or sub record, then first WorkCheck fragment.",
        "old": "Read terminal.stop.axis from the selected healthy record; must differ from new.",
        "new": "construction",
        "prefix": "All whole preceding records byte-identical and hash equal to derived SHA-256; compare earlier fragments canonically.",
        "strength": "Entire selected canonical record must equal the healthy record with only the axis changed. Later output not compared by this detector.",
    },
    "A6": {
        "phase": "ConstructionCheck", "field": "terminal.stop.axis",
        "select": "First add or sub record, then first ConstructionCheck fragment; AG03 and AW14 remain separate.",
        "old": "Read terminal.stop.axis from the selected healthy record; must differ from new.",
        "new": "work",
        "prefix": "All whole preceding records byte-identical and hash equal to derived SHA-256; compare earlier fragments canonically.",
        "strength": "Entire selected canonical record must equal the healthy record with only the axis changed. Later output not compared by this detector.",
    },
    "A7": {
        "phase": "pre-entry", "field": "kind",
        "select": "Exactly one healthy pre-entry record, index 0. Require actual d0.entry, integer visit 1, kind private-event, event entry, phase Commit.",
        "old": "pre-entry", "new": "private-event",
        "prefix": "Empty. Actual observer, batch, start and reading compare with the corresponding healthy fields by get().",
        "strength": "Selected canonical substitution, not deleting the line and not comparing the entire actual record or later output.",
    },
    "A8": {
        "phase": "reader", "field": "record",
        "select": "Last healthy record has kind check-reader. Spec tags it d0.n0, visit 1; no corresponding actual record exists.",
        "old": "Decoded final healthy record.", "new": None,
        "prefix": "Every actual record is a whole preceding healthy record, byte-identical; compare prefix SHA-256 too.",
        "strength": "Exact truncation by one final healthy reader record; nothing can replace it or follow its former position. Earlier projection context is in the public label, not an extra predicate in the detector.",
    },
}
KEYED_ATTACHMENT = (
    "Supply an independently keyed private judge entry and the exact selected historical bytes. "
    "Bind ordinal, fixture_key, control, observer, source and healthy stream (length and SHA-256), "
    "derive record index, site, visit, fragment where present, field, prefix and values from those bytes, "
    "and compare actual observed record and semantic location before attaching the judge's spelling. "
    "Do not match by phase text, prefix hash alone, subject name, or variant alone."
)

class Refusal(ValueError):
    pass

def require(condition, stage):
    if not condition:
        raise Refusal(stage)

def timestamp():
    return datetime.now(timezone.utc).isoformat()

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def digest_pair(raw):
    return {"bytes": len(raw), "sha256": sha(raw)}

def canonical(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")

def format_json(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2,
                                 allow_nan=False) + "\n").encode("utf-8"))

def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate key")
    return result

def read_small(path, cap=1_048_576):
    with path.open("rb") as f:
        raw = f.read(cap + 1)
    require(len(raw) <= cap, "CAPPED input")
    return raw

def decode(raw):
    require(len(raw) <= 1_048_576, "CAPPED frame")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)

def verify_inputs(root):
    files = {p: read_small(root / p) for p in INPUTS}
    for p, raw in files.items():
        require(sha(raw) == INPUTS[p], "public input digest: " + p)
    return files

def is_label(x):
    return (type(x) is dict and set(x) == {"bytes", "sha256", "path"}
            and type(x["bytes"]) is int and x["bytes"] > 0
            and type(x["path"]) is str
            and isinstance(x["sha256"], str) and re.fullmatch("[0-9a-f]{64}", x["sha256"]) is not None)

def keyed_rows(files):
    rows = decode(files[TABLE])["rows"]
    require(type(rows) is list and len(rows) == 186, "population")
    neighbours, selected = [], {}
    for ordinal, row in enumerate(rows[112:126], 112):
        kind, fixture = KINDS[(ordinal - 112) // 2]
        observer = OBSERVERS[(ordinal - 112) % 2]
        require(row["variant"] == f"{kind}/{fixture}" and row["control"] == kind
                and row["start"] == fixture and row["observer"] == observer,
                "selection or neighbour identity")
        if not 114 <= ordinal <= 123:
            neighbours.append({k: row[k] for k in ("fixture_key", "variant", "observer", "first_detector_phase")}
                              | {"ordinal": ordinal})
            continue
        require(row["comparison"] == "required mismatch against healthy stream"
                and is_label(row["source"]) and is_label(row["stream"]), "selection metadata")
        require(row["source"]["path"].endswith("/" + fixture + ".json"), "source path label")
        tag = str(ordinal) + "|" + kind + "|" + row["fixture_key"] + "|" + observer
        require(tag not in selected, "duplicate translation key")
        meta = {"ordinal": ordinal} | {k: row[k] for k in META if k != "ordinal"}
        for optional in ("physical_state", "comparison_target", "last_expected_commit_basis", "mutant_suffix"):
            if optional in row:
                meta[optional] = row[optional]
        fixed = ({"index": 0, "site": "d0.entry", "visit": 1,
                  "prefix_sha256": sha(b""), "kind_old": "pre-entry", "kind_new": "private-event"}
                 if kind == "A7" else {"site": "d0.n0", "visit": 1, "new_record": None}
                 if kind == "A8" else {})
        selected[tag] = dict(public_row=meta, public_rule=kind, code_fixed_fields=fixed,
                             historical_binding={
                                 "private_judge_label": None, "historical_index": None,
                                 "historical_fragment_ordinal": None, "historical_prefix_sha256": None,
                                 "historical_site_and_visit_from_capture": None,
                                 "historical_old_new_actual_values": None,
                                 "synthetic_values_are_not_historical": True,
                                 "status": "NOT RUN: unlisted historical capture and private table not opened",
                             })
    for i in range(114, 124, 2):
        a, b = rows[i], rows[i + 1]
        require(all(a[k] == b[k] for k in ("fixture_key", "variant", "control", "source", "reading"))
                and a["stream"]["sha256"] != b["stream"]["sha256"], "observer twin binding")
    require(rows[116]["fixture_key"] != rows[118]["fixture_key"]
            and rows[116]["source"]["sha256"] != rows[118]["source"]["sha256"], "A6 fixture separation")
    return dict(schema="public F6 location crosswalk v1", base=PIN, population=len(rows),
                selection="Zero-based inclusive 114–123", neighbours=neighbours,
                translations=selected, rules=RULES, attachment_condition=KEYED_ATTACHMENT)

def info(raw):
    lines = raw.splitlines(keepends=True)
    require(len(raw) <= 16384 and len(lines) <= 8, "CAPPED synthetic stream")
    return lines

def derive(control, healthy, source):
    """Mirror the four relevant compare.difference cases; never run repo code."""
    decode(source)
    lines = info(healthy)
    if control == "A7":
        require(len(lines) == 1 and decode(lines[0])["kind"] == "pre-entry", "missing report fixture")
        return dict(index=0, site="d0.entry", visit=1, phase="pre-entry", field="kind",
                    old="pre-entry", new="private-event", prefix=sha(b""))
    if control == "A8":
        require(bool(lines) and decode(lines[-1])["kind"] == "check-reader", "reader fixture")
        return dict(index=len(lines) - 1, site="d0.n0", visit=1, phase="reader", field="record",
                    old=decode(lines[-1]), new=None, prefix=sha(b"".join(lines[:-1])))
    require(control in NEW_AXIS, "unknown public rule")
    i, record = next((i, r) for i, line in enumerate(lines)
                     if (r := decode(line)).get("event") in ("add", "sub"))
    j = next(j for j, f in enumerate(record["fragments"]) if f["phase"] == PHASE[control])
    old, new = record["terminal"]["stop"]["axis"], NEW_AXIS[control]
    require(old != new, "unchanged plant")
    return dict(index=i, name=None, site=record["site"], visit=record["visit"],
                phase=PHASE[control], fragment=j, field="terminal.stop.axis",
                old=old, new=new, prefix=sha(b"".join(lines[:i])),
                earlier=record["fragments"][:j])

def detector(control, actual, healthy, spec):
    """Mirror compare.detector for A5–A8; is not the full compare() gate."""
    a, b = info(actual), info(healthy)
    i = spec["index"]
    require(a[:i] == b[:i] and sha(b"".join(a[:i])) == spec["prefix"], "preceding records")
    if control == "A8":
        require(len(a) == i, "reader suffix")
        return
    require(i < len(a), "missing event")
    u, v = decode(a[i]), decode(b[i])
    require(a[i] == canonical(u) and u["site"] == spec["site"]
            and type(u["visit"]) is int and u["visit"] == spec["visit"], "site or visit")
    if control == "A7":
        require(u["kind"] == spec["new"] and u["event"] == "entry" and u["phase"] == "Commit"
                and all(u.get(k) == v.get(k) for k in ("observer", "batch", "start", "reading")),
                "missing report")
        return
    for k in PRE_FIELDS:
        require(canonical(u.get(k)) == canonical(v.get(k)) and (k in u) == (k in v), "earlier " + k)
    j = spec["fragment"]
    require(canonical(u["fragments"][:j]) == canonical(spec["earlier"]), "earlier fragments")
    v["terminal"]["stop"]["axis"] = spec["new"]
    require(canonical(v) == a[i], "wrong refusal record")

def seed(meta):
    """Build tiny synthetic byte streams independently of the detector model."""
    arm, ordinal = meta["control"], meta["ordinal"]
    tags = dict(batch="B13", observer=meta["observer"], start=meta["start"], reading="metered")
    source = canonical({"pool": {"v0": 1}, "synthetic_start": tags["start"]}).decode()
    entry = tags | dict(kind="private-event", event="entry", phase="Commit",
                        site="d0.entry", visit=1, activation=1,
                        start_context={"synthetic": ordinal})
    projection = tags | dict(kind="public-projection", projection={"synthetic_result": 3})
    reader = tags | dict(kind="check-reader", answer={"synthetic": "complete"})
    if arm in ("A5", "A6"):
        # Predicted index 1 and fragment 1 in this constructed layout only.
        refusal = tags | dict(kind="private-event", site="d0.n0", visit=1, event="add",
                              source={"synthetic_start": tags["start"]},
                              phase=PHASE[arm],
                              fragments=[{"phase": "Quote", "requested": [4, 2]},
                                         {"phase": PHASE[arm], "refused": True}],
                              terminal={"stop": {"axis": "work" if arm == "A5" else "construction",
                                                 "shortfall": ordinal, "phase": PHASE[arm]}})
        changed = copy.deepcopy(refusal)
        changed["terminal"]["stop"]["axis"] = "construction" if arm == "A5" else "work"
        records, planted = [entry, refusal, projection], [entry, changed, projection]
        predicted = dict(index=1, fragment=1, field="terminal.stop.axis",
                         old=refusal["terminal"]["stop"]["axis"], new=changed["terminal"]["stop"]["axis"])
    elif arm == "A7":
        records, planted = [tags | dict(kind="pre-entry", reason="synthetic refusal")], [entry, projection]
        predicted = dict(index=0, field="kind", old="pre-entry", new="private-event")
    else:
        records, planted = [entry, projection, reader], [entry, projection]
        predicted = dict(index=2, field="record", old=reader, new=None)
    healthy, actual = wire(records), wire(planted)
    identity = {k: meta[k] for k in META}
    return dict(id=ordinal, source=source, healthy=healthy, actual=actual, identity=identity,
                expected_difference=predicted)

def wire(rows):
    return b"".join(canonical(row) for row in rows).decode()

def changed_field(case, index, path, value, side="actual"):
    lines = case[side].encode("utf-8").splitlines(keepends=True)
    obj = decode(lines[index])
    d = obj
    for key in path[:-1]:
        d = d[key]
    d[path[-1]] = value
    lines[index] = canonical(obj)
    case[side] = b"".join(lines).decode()

def fixture_pack(crosswalk):
    originals = {v["public_row"]["ordinal"]: seed(v["public_row"])
                 for v in crosswalk["translations"].values()}
    anchors, cases = {}, []
    for i, a in originals.items():
        anchors[str(i)] = {"source": digest_pair(a["source"].encode()),
                           "healthy": digest_pair(a["healthy"].encode()),
                           "expected_changed": a["actual"],
                           "expected_difference": a["expected_difference"]}
        cases.append({k: v for k, v in a.items() if k not in ("id", "expected_difference")}
                     | {"name": f"pair-{i}", "ordinal": i,
                        "predict": {"first": "accept", "bare": "accept", "whole_changed_equal": True}})
    def edit(i, name, f, first, *, bare=None, whole=False):
        c = copy.deepcopy(originals[i])
        f(c)
        cases.append({k: v for k, v in c.items() if k not in ("id", "expected_difference")}
                     | {"name": name, "ordinal": i,
                        "predict": {"first": first, "bare": first if bare is None else bare,
                                    "whole_changed_equal": whole}})
    def field(index, path, value, side="actual"):
        return lambda c: changed_field(c, index, path, value, side)
    def replace(c, k, v):
        c[k] = v
    def identity(k, v):
        return lambda c: replace(c["identity"], k, v)
    def keep(c, n):
        c["actual"] = "".join(c["actual"].splitlines(keepends=True)[:n])
    edit(114, "a5-earlier-byte", field(0, ["activation"], 2), "preceding records")
    edit(114, "a5-bool-visit", field(1, ["visit"], True), "site or visit")
    edit(114, "a5-wrong-axis", field(1, ["terminal","stop","axis"], "work"), "wrong refusal record")
    edit(114, "a5-second-field", field(1, ["terminal","stop","shortfall"], 0), "wrong refusal record")
    edit(114, "a5-earlier-fragment", field(1, ["fragments",0,"requested"], [3,2]), "earlier fragments")
    def spaces(c):
        lines = c["actual"].splitlines(keepends=True)
        lines[1] = " " + lines[1]
        c["actual"] = "".join(lines)
    edit(114, "a5-noncanonical-line", spaces, "site or visit")
    edit(114, "a5-later-projection", field(2, ["projection","synthetic_result"], 6), "accept")
    edit(114, "a5-later-suffix-absent", lambda c: keep(c, 2), "accept")
    def cross_refusal(c):
        lines = c["actual"].splitlines(keepends=True)
        lines[1] = originals[118]["actual"].splitlines(keepends=True)[1]
        c["actual"] = "".join(lines)
    edit(116, "a6-exchanged-target", cross_refusal, "earlier source")
    edit(116, "a6-exchanged-fixture-key", identity("fixture_key", originals[118]["identity"]["fixture_key"]),
         "row fixture_key", bare="accept", whole=True)
    edit(116, "a6-exchanged-source-label", identity("source", originals[118]["identity"]["source"]),
         "row source", bare="accept", whole=True)
    edit(116, "a6-exchanged-entire-actual", lambda c: replace(c,"actual",originals[118]["actual"]),
         "preceding records")
    edit(116, "a6-wrong-axis", field(1, ["terminal","stop","axis"], "construction"), "wrong refusal record")
    edit(116, "a6-missing-event", lambda c: keep(c,1), "missing event")
    edit(116, "a6-wrong-site", field(1, ["site"], "d0.n1"), "site or visit")
    edit(117, "a6-observer-in-record", field(1, ["observer"], "ordinary"), "earlier observer")
    edit(117, "a6-observer-in-selection", identity("observer", "ordinary"),
         "row observer", bare="accept", whole=True)
    edit(120, "a7-just-delete", lambda c: keep(c,0), "missing event")
    edit(120, "a7-not-commit", field(0, ["phase"], "Stage"), "missing report")
    edit(120, "a7-altered-batch", field(0, ["batch"], "OTHER"), "missing report")
    edit(120, "a7-altered-reading", field(0, ["reading"], None), "missing report")
    edit(120, "a7-altered-observer", field(0, ["observer"], "linked-exact"), "missing report")
    edit(120, "a7-altered-unchecked-context", field(0, ["start_context"], {"synthetic": 999}), "accept")
    edit(120, "a7-bool-visit", field(0, ["visit"], True), "site or visit")
    edit(121, "a7-later-projection", field(1, ["projection","synthetic_result"], 9), "accept")
    edit(122, "a8-retained-reader", lambda c: replace(c,"actual",c["healthy"]), "reader suffix")
    edit(122, "a8-replaced-reader", lambda c: replace(c,"actual",c["actual"] +
         canonical({"kind":"not-reader"}).decode()), "reader suffix")
    edit(122, "a8-altered-prefix-same-count", field(1, ["projection","synthetic_result"], 9),
         "preceding records")
    edit(122, "a8-same-prefix-wrong-healthy-reader", field(2, ["answer","synthetic"], "other", "healthy"),
         "synthetic healthy binding", bare="accept", whole=True)
    edit(122, "a8-omit-projection-too", lambda c: keep(c,1), "preceding records")
    edit(123, "a8-observer-in-selection", identity("observer", "ordinary"),
         "row observer", bare="accept", whole=True)
    return dict(scope="Synthetic byte sequences, no historical capture or compiler output.",
                anchors=anchors, cases=cases)

def bare_result(kind, case):
    a, b, s = (case[k].encode("utf-8") for k in ("actual", "healthy", "source"))
    try:
        spec = derive(kind, b, s)
        detector(kind, a, b, spec)
        return "accept", spec
    except Refusal as exc:
        return str(exc), None
    except (KeyError, ValueError, IndexError, TypeError, StopIteration, AttributeError):
        return "malformed synthetic input", None

def evaluate(pack, crosswalk):
    lookup = {v["public_row"]["ordinal"]: v["public_row"] for v in crosswalk["translations"].values()}
    require(set(pack["anchors"]) == {str(i) for i in lookup}, "synthetic anchor population")
    require(30 <= len(pack["cases"]) <= 50, "CAPPED fixture population")
    names, done = set(), []
    for case in pack["cases"]:
        name = case["name"]
        require(name not in names, "duplicate case")
        names.add(name)
        i = case["ordinal"]
        require(type(i) is int and i in lookup, "case ordinal")
        meta, expected = lookup[i], pack["anchors"][str(i)]
        a, b, s = (case[k].encode("utf-8") for k in ("actual", "healthy", "source"))
        # Validate caps on all cases, even when the normal route stops at the binding layer.
        info(a)
        info(b)
        require(len(s) <= 4096, "CAPPED synthetic source")
        bare, spec = bare_result(meta["control"], case)
        try:
            require(set(case["identity"]) == set(META), "row metadata shape")
            for k in META:
                require(canonical(case["identity"][k]) == canonical(meta[k]), "row " + k)
            require(digest_pair(s) == expected["source"], "synthetic source binding")
            require(digest_pair(b) == expected["healthy"], "synthetic healthy binding")
            first = bare
        except Refusal as exc:
            first = str(exc)
        prediction = case["predict"]
        actual = dict(first=first, bare=bare, whole_changed_equal=(a == expected["expected_changed"].encode()))
        if name == f"pair-{i}":
            require(spec is not None and all(canonical(spec[k]) == canonical(v)
                    for k,v in expected["expected_difference"].items()), "base witness prediction")
        require(actual == prediction, "unexpected " + name + ": " + repr(actual))
        done.append(dict(name=name, ordinal=i, **actual, **({"spec": spec} if name == f"pair-{i}" else {})))
    require({f"pair-{i}" for i in lookup} <= names, "missing matching pairs")
    return done

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare","check"))
    parser.add_argument("--inputs", default="../inputs", type=Path)
    parser.add_argument("--output", default=".", type=Path)
    args = parser.parse_args()
    files = verify_inputs(args.inputs)
    crosswalk = keyed_rows(files)
    out = args.output
    if args.action == "prepare":
        require(not any((out / p).exists() for p in ("F6.json","FIXTURES.json","PREDICTIONS.md")),
                "pretest objects already exist")
        pack = fixture_pack(crosswalk)
        format_json(out / "F6.json", crosswalk)
        format_json(out / "FIXTURES.json", pack)
        predictions = ["# Predictions recorded before executing the checker", "",
                       "UTC: " + timestamp(), "",
                       "PROPOSED. Ten constructed positive pairs pass. The mutations are pre-labelled below.",
                       "'Bare' intentionally omits row and byte bindings; 'whole' means exact equality to the separately constructed synthetic changed stream, not the project gate.",
                       "Source-selection population: 186, select 10. Per stream: at most eight lines.", "",
                       "| Case | First result | Bare detector | Whole changed bytes equal |",
                       "|---|---|---|---|"]
        for c in pack["cases"]:
            p = c["predict"]
            predictions.append(f"| {c['name']} | {p['first']} | {p['bare']} | {p['whole_changed_equal']} |")
        (out / "PREDICTIONS.md").write_bytes(("\n".join(predictions) + "\n").encode())
        print("PREPARED, no cases evaluated:", timestamp(), len(pack["cases"]))
        return
    print("START UTC", timestamp(), "Python", sys.version.split()[0])
    for p in ("F6.json", "FIXTURES.json", "PREDICTIONS.md"):
        print("PRETEST", p, sha(read_small(out / p)))
    require(crosswalk == decode(read_small(out / "F6.json")), "crosswalk public derivation")
    checked = evaluate(decode(read_small(out / "FIXTURES.json")), crosswalk)
    format_json(out / "RESULTS.json", checked)
    for r in checked:
        print(r["name"], r["first"], "bare=" + r["bare"],
              "whole-changed=" + str(r["whole_changed_equal"]), sep="\t")
    print("PASS", len(checked), "cases;", sum(r["name"].startswith("pair-") for r in checked),
          "base pairs;", sum(r["first"] != "accept" for r in checked), "refusals; UTC", timestamp())

if __name__ == "__main__":
    main()
