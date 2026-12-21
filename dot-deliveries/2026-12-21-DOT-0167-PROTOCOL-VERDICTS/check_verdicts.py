#!/usr/bin/env python3
"""Card 0167: sole-runtime Python desk model. Read exactly three pinned public files."""
from __future__ import annotations
import argparse
import ast
import collections
import copy
import hashlib
import json
from pathlib import Path
import re

PIN = "554bea9417426cbcedfb2d0117e2b274058d5a66"
HASHES = {
    "compiler/boundary_checks.py": "12b15c24f2c9ec8b77f03a47427825401d7924e3c4912164059ce5f4e8f4dd91",
    "compiler/fixtures/boundaries/protocol.json": "5555e9ca4ad9bb140868f393bd273a1630af89535080e8f4e97c30937325435f",
    "compiler/fixtures/boundaries/protocol_probe.ml": "874cc5c6a76dbf9c41c8319aac1eb4ddd9bea9329f5c6dba5408419c66ce7c7c",
}
SYNTHETIC_LABELS = {
    "contract_manifest_sha256": "loom-card-0167:synthetic-contract-manifest",
    "build_snapshot_sha256": "loom-card-0167:synthetic-build-snapshot",
}
ROWS_MANUAL = {
    "A-T1": ["at1-root", "at1-edge", "at1-child", "at1-emit", "at1-render"],
    "A-T2": [],
    "A-T3": ["at3-quote"],
    "A-T4": ["at4-unavailable"],
    "A-T5": [],
    "A-T6": ["at6-guards"],
    "A-T7": [],
    "A-D2": [],
    "A-D3": [],
    "N5": [],
    "Entry": [],
    "tuple-payment": ["tuplepayment-short", "tuplepayment-exact"],
}
SUBS = [None, False, True, 0, 1, "", "1"]
TAGS = {type(None): "null", bool: "boolean", int: "integer", str: "string", dict: "object", list: "array"}
GENERIC = ("internal_space", "omit_lf", "double_lf", "format_lf", "exit_nonzero", "stderr_nonempty")
LIMITS = {"scalar_leaves": 512, "variant_labels": 8192, "raw_bytes_per_record": 65536}
MUTANTS = ("python_scalar_equality", "ignore_object_membership", "ignore_array_order",
           "ignore_trailing_lf", "ignore_exactly_one_lf", "ignore_exact_quote",
           "ignore_exit", "ignore_stderr")


def digest(b):
    return hashlib.sha256(b).hexdigest()


def reject_literal(s):
    raise ValueError(f"not a plain integer JSON token: {s}")


def keep_unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate keys outside modeled domain")
        result[k] = v
    return result


def load_data(root):
    data = {}
    for path, want in HASHES.items():
        b = (root / path).read_bytes()
        if digest(b) != want:
            raise ValueError(f"public input binding failed: {path}")
        data[path] = b.decode("utf-8")
    return [data[path] for path in HASHES]


def checked_selection(harness, probe, cases):
    module = ast.parse(harness)  # syntax tree only; never execute or import it.
    row_node, = [n.value for n in module.body if isinstance(n, ast.Assign)
                 and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                 and n.targets[0].id == "ROWS"]
    assert isinstance(row_node, ast.Tuple)
    assert all(isinstance(x, ast.Constant) and type(x.value) is str for x in row_node.elts)
    rows = [x.value for x in row_node.elts]
    assert rows == list(ROWS_MANUAL)
    assert 'name.startswith(row.lower().replace("-", "") + "-")' in harness
    selectors = {r: [n for n in cases if n.startswith(r.lower().replace("-", "") + "-")] for r in rows}
    assert selectors == ROWS_MANUAL
    assert collections.Counter(n for v in selectors.values() for n in v) == collections.Counter(cases.keys())
    start = probe.index("let run = function")
    stop = probe.index("let () =", start)
    dispatch = {}
    for line, s in enumerate(probe.splitlines(), 1):
        match = re.fullmatch(r'  \| "([^"]+)" -> (.*)', s)
        if match and s in probe[start:stop].splitlines():
            key, action = match.groups()
            assert key not in dispatch
            dispatch[key] = {"action": action, "line": line}
    assert set(dispatch) == cases.keys()
    for key, obj in cases.items():
        assert obj["case"] == key
        if key.startswith("at1-"):
            assert dispatch[key]["action"] == f'graph_case "{key}" "{obj["limit"]}"'
        if key.startswith("tuplepayment-"):
            assert dispatch[key]["action"] == f'tuple_payment_case "{key}" "{obj["accounting"]["budget"]}"'
    assert [dispatch[k]["action"] for k in ("at3-quote", "at4-unavailable", "at6-guards")] == [
        "quote_case ()", "unavailable_case ()", "guards_case ()"]
    for snippet in (
        "json.loads(raw, object_pairs_hook=driver_cases.unique_object)",
        "json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True)",
        'observed["exit_code"] == 0 and not observed["stderr"] and matches',
        'raw.endswith("\\n") and raw.count("\\n") == 1',
        'bytes.fromhex(expected["quoted_hex"]) in raw.encode("utf-8")',
        'wrong["report"]["execution"]["started"] = 1',
        'wrong["entry"]["callbacks"] = True',
        'compare_protocol(json.dumps(wrong) + "\\n", expected)',
        'decoded is not None and not accepted',
    ):
        assert snippet in harness, snippet
    return rows, selectors, dispatch


def scalar_model(actual, expected):
    """Definition A: compare categories and contents recursively."""
    t = type(expected)
    if type(actual) is not t:
        return False
    if t is dict:
        return actual.keys() == expected.keys() and all(scalar_model(actual[k], expected[k]) for k in expected)
    if t is list:
        return len(actual) == len(expected) and all(scalar_model(x, y) for x, y in zip(actual, expected))
    assert t in (type(None), bool, int, str)
    return actual == expected


def state(parsed, match, trailing, single, quote, exit_ok, stderr_ok):
    raw = trailing and single and quote
    return {"parsed": parsed, "decoded_equal": match, "trailing_lf": trailing, "exactly_one_lf": single,
            "quote_gate": quote, "raw_gate": raw, "exit_zero": exit_ok, "stderr_empty": stderr_ok,
            "process_gate": exit_ok and stderr_ok, "accepted": match and raw and exit_ok and stderr_ok}


def structural_channels(raw, expected, exit_code, stderr, quote):
    try:
        actual = json.loads(raw.decode("utf-8"), object_pairs_hook=keep_unique_pairs,
                            parse_float=reject_literal, parse_constant=reject_literal)
    except (UnicodeError, ValueError):
        parsed, match, actual = False, False, None
    else:
        parsed, match = True, scalar_model(actual, expected)
    chunks = raw.split(b"\n")
    quote_starts = [i for i, b in enumerate(raw) if quote and b == quote[0]] if quote else []
    return state(parsed, match, chunks[-1] == b"" and len(chunks) > 1, len(chunks) == 2,
                 quote is None or any(raw[i:i+len(quote)] == quote for i in quote_starts),
                 exit_code in (0,), len(stderr) == 0), actual


def harness_channels(raw, expected, exit_code, stderr, quote):
    """Definition B: explicit source transcription; unique-key plain JSON only."""
    s = raw.decode("utf-8")
    try:
        decoded = json.loads(s, object_pairs_hook=keep_unique_pairs,
                             parse_float=reject_literal, parse_constant=reject_literal)
    except ValueError:
        decoded, matches, parsed = None, False, False
    else:
        matches = json.dumps(decoded, sort_keys=True) == json.dumps(expected, sort_keys=True)
        parsed = True
    trailing = s.endswith("\n")
    single = s.count("\n") == 1
    passed = exit_code == 0 and not stderr and matches and trailing and single
    quote_ok = True
    if quote is not None:
        quote_ok = quote in s.encode("utf-8")
        passed = passed and quote_ok
    result = state(parsed, matches, trailing, single, quote_ok, exit_code == 0, not stderr)
    assert result["accepted"] == passed
    return result


def pointer(path):
    return "".join("/" + str(p).replace("~", "~0").replace("/", "~1") for p in path)


def walk(obj, p=()):
    yield (p, obj)
    if type(obj) is dict:
        for k, v in obj.items():
            yield from walk(v, (*p, k))
    elif type(obj) is list:
        for i, v in enumerate(obj):
            yield from walk(v, (*p, i))


def locate(obj, path):
    for p in path:
        obj = obj[p]
    return obj


def replace(obj, path, value):
    if not path:
        return value
    locate(obj, path[:-1])[path[-1]] = value
    return obj


def item(kind, path=(), **kwargs):
    return {"kind": kind, "path": list(path), "pointer": pointer(path), **kwargs}


def generate(expected, special):
    yield item("baseline")
    nodes = list(walk(expected))
    for p, v in nodes:
        if type(v) not in (dict, list):
            for sub in SUBS:
                yield item("scalar_substitution", p, replacement=sub, replacement_category=TAGS[type(sub)])
    for p, v in nodes:
        if type(v) is dict:
            for key in v:
                yield item("delete_member", (*p, key))
    for p, v in nodes:
        if type(v) is list:
            for i in range(len(v)-1):
                yield item("swap_adjacent", p, left_index=i)
    for p, v in nodes:
        if type(v) is dict and len(v) > 1:
            yield item("reverse_object_keys", p)
    for kind in GENERIC:
        yield item(kind)
    if special == "at1-root":
        # Supplemental orthogonal witness: one interior LF, not at the end.
        yield item("move_lf_inside")
    if special == "at3-quote":
        yield item("alternate_quote_spelling", ("rendered",))
    if special == "at4-unavailable":
        yield item("supplied_wrong_type", ("report", "execution", "started"), replacement=1,
                   replacement_category="integer")
    elif special == "at6-guards":
        yield item("supplied_wrong_type", ("entry", "callbacks"), replacement=True,
                   replacement_category="boolean")


def compact(obj, quote, before, alt=False):
    def dump(o):
        return json.dumps(o, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    chunks = []
    for k, v in obj.items():
        if k == "rendered" and quote and scalar_model(v, before["rendered"]):
            token = quote.decode("utf-8") if not alt else dump(v)
            assert json.loads(token) == v
        else:
            token = dump(v)
        chunks.append(dump(k) + ":" + token)
    return ("{" + ",".join(chunks) + "}\n").encode("utf-8")


def perturb(expected, mutation, quote):
    o = copy.deepcopy(expected)
    op, p = mutation["kind"], mutation["path"]
    if op in ("scalar_substitution", "supplied_wrong_type"):
        o = replace(o, p, mutation["replacement"])
    elif op == "delete_member":
        del locate(o, p[:-1])[p[-1]]
    elif op == "swap_adjacent":
        a, i = locate(o, p), mutation["left_index"]
        a[i], a[i+1] = a[i+1], a[i]
    elif op == "reverse_object_keys":
        o = replace(o, p, dict(reversed(list(locate(o, p).items()))))
    raw = (json.dumps(o) + "\n").encode("utf-8") if op == "supplied_wrong_type" else \
        compact(o, quote, expected, alt=op == "alternate_quote_spelling")
    code, stderr = 0, b""
    if op == "internal_space":
        raw = raw[:1] + b" " + raw[1:]
    elif op == "omit_lf":
        raw = raw[:-1]
    elif op == "double_lf":
        raw += b"\n"
    elif op == "format_lf":
        raw = raw[:1] + b"\n" + raw[1:]
    elif op == "move_lf_inside":
        raw = raw[:1] + b"\n" + raw[1:-1]
    elif op == "exit_nonzero":
        code = 2
    elif op == "stderr_nonempty":
        stderr = b"synthetic stderr\n"
    return raw, code, stderr


def ignore_members(a, b):
    if type(a) is dict and type(b) is dict:
        return all(ignore_members(a[k], b[k]) for k in a.keys() & b.keys())
    if type(a) is list and type(b) is list:
        return len(a) == len(b) and all(ignore_members(x, y) for x, y in zip(a, b))
    return scalar_model(a, b)


def unordered(x):
    if type(x) is dict:
        return (TAGS[type(x)], tuple((k, unordered(v)) for k, v in sorted(x.items())))
    if type(x) is list:
        return (TAGS[type(x)], tuple(sorted((unordered(v) for v in x), key=repr)))
    return (TAGS[type(x)], x)


def weakened(name, observed, actual, expected):
    checks = [observed[k] for k in ("decoded_equal", "trailing_lf", "exactly_one_lf",
                                    "quote_gate", "exit_zero", "stderr_empty")]
    if name == "python_scalar_equality":
        checks[0] = observed["parsed"] and actual == expected
    elif name == "ignore_object_membership":
        checks[0] = observed["parsed"] and ignore_members(actual, expected)
    elif name == "ignore_array_order":
        checks[0] = observed["parsed"] and unordered(actual) == unordered(expected)
    else:
        checks[{
            "ignore_trailing_lf": 1, "ignore_exactly_one_lf": 2, "ignore_exact_quote": 3,
            "ignore_exit": 4, "ignore_stderr": 5,
        }[name]] = True
    return all(checks)


def packet(root):
    harness, fixtures, probe = load_data(root)
    cases = json.loads(fixtures, object_pairs_hook=keep_unique_pairs,
                       parse_float=reject_literal, parse_constant=reject_literal)
    assert len(cases) == 10
    rows, selected, dispatch = checked_selection(harness, probe, cases)
    ids = {k: digest(v.encode("ascii")) for k, v in SYNTHETIC_LABELS.items()}
    assert len(set(ids.values())) == 2
    assert not (ids.keys() & cases["at4-unavailable"]["report"].keys())
    cases["at4-unavailable"]["report"].update(ids)
    totals, by_kind = collections.Counter(), {}
    mutants = {m: {"differing_labels": 0, "first_witness": None} for m in MUTANTS}
    equivalent, full, path_census, controls, base = [], [], {}, [], {}
    max_bytes = 0
    for name, expected in cases.items():
        quote = bytes.fromhex(expected["quoted_hex"]) if name == "at3-quote" else None
        assert quote is None or json.loads(quote.decode()) == expected["rendered"]
        path_census[name] = {pointer(p): {"path": list(p), "kind": TAGS[type(v)], "value": v}
                             for p, v in walk(expected) if type(v) not in (dict, list)}
        totals["scalar_leaves"] += len(path_census[name])
        if totals["scalar_leaves"] > LIMITS["scalar_leaves"]:
            raise RuntimeError("CAPPED: global scalar leaves")
        for index, mut in enumerate(generate(expected, name)):
            if totals["labels"] >= LIMITS["variant_labels"]:
                raise RuntimeError("CAPPED: record labels")
            kind = mut["kind"]
            raw, code, stderr = perturb(expected, mut, quote)
            max_bytes = max(max_bytes, len(raw))
            if len(raw) > LIMITS["raw_bytes_per_record"]:
                raise RuntimeError("CAPPED: raw bytes per record")
            a, actual = structural_channels(raw, expected, code, stderr, quote)
            b = harness_channels(raw, expected, code, stderr, quote)
            if a != b:
                raise AssertionError(("first model difference", name, index, mut, a, b))
            row_id = f"{name}#{index:03d}"
            row = {"id": row_id, "case": name, **mut, **a, "stdout_sha256": digest(raw),
                   "stdout_bytes": len(raw), "exit": code, "stderr": stderr.decode("utf-8")}
            full.append(row)
            k = by_kind.setdefault(kind, collections.Counter())
            for count in (k, totals):
                count["labels"] += 1
                for field in ("parsed", "decoded_equal", "raw_gate", "process_gate", "accepted",
                              "quote_gate", "exactly_one_lf", "trailing_lf"):
                    count[field] += a[field]
            if kind == "baseline":
                assert a["accepted"]
                base[name] = {"stdout": raw.decode("utf-8"), "bytes": len(raw), "id": row_id, "sha256": digest(raw)}
            elif a["accepted"]:
                equivalent.append(row_id)
            if kind == "supplied_wrong_type":
                assert a["parsed"] and not a["decoded_equal"] and not a["accepted"]
                controls.append({"id": row_id, "decoded_object": actual, "actual_stdout": raw.decode(),
                                 "control_checks_parse_and_inequality": True})
            for m in MUTANTS:
                weak = weakened(m, a, actual, expected)
                if weak != a["accepted"]:
                    mrec = mutants[m]
                    mrec["differing_labels"] += 1
                    if mrec["first_witness"] is None:
                        mrec["first_witness"] = {**row, "weak_accepts": weak, "stdout": raw.decode()}
    assert len(controls) == 2
    assert all(v["first_witness"] is not None for v in mutants.values()), [k for k,v in mutants.items() if v["first_witness"] is None]
    assert ["at4-unavailable", "at6-guards"] == [c["decoded_object"]["case"] for c in controls]
    return {
        "pin": PIN, "limits": LIMITS,
        "scope": "Modeled positive comparisons on strict UTF-8 unique-key plain JSON only; no helper/native execution.",
        "rows": [{"row": r, "prefix": r.lower().replace("-", "") + "-", "protocol_cases": selected[r]} for r in rows],
        "inventory": {k: {"row": next(r for r in rows if k in selected[r]), "probe_dispatch": dispatch[k],
                          "expected": v, "scalar_count": len(path_census[k])} for k, v in cases.items()},
        "synthetic_hashes": {k: {"public_label": v, "sha256": ids[k]} for k, v in SYNTHETIC_LABELS.items()},
        "baselines": base, "scalar_census": path_census, "counts": dict(totals),
        "counts_by_kind": {k: dict(v) for k, v in by_kind.items()},
        "observed_max_stdout_bytes": max_bytes, "equality_acceptance_labels_excluding_baseline": equivalent,
        "mutants": mutants, "source_negative_controls": controls, "records": full,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--public-root", type=Path, required=True)
    modes = ap.add_mutually_exclusive_group(required=True)
    modes.add_argument("--write", type=Path)
    modes.add_argument("--verify", type=Path)
    a = ap.parse_args()
    o = packet(a.public_root)
    b = (json.dumps(o, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    if a.write:
        a.write.write_bytes(b)
    else:
        assert b == a.verify.read_bytes(), "packet replay differs"
    print("PASS: two desk models, exact public source bindings, ten dispatches, and two negative controls")
    print("TOTALS", json.dumps(o["counts"], sort_keys=True))
    print("TYPES", json.dumps({k: {"n": v["labels"], "equal": v["decoded_equal"], "accept": v["accepted"]} for k,v in o["counts_by_kind"].items()}))
    print("MAX", o["observed_max_stdout_bytes"], "bytes / 65,536")
    print("MUTANTS", json.dumps({k: [v["differing_labels"], v["first_witness"]["id"]] for k,v in o["mutants"].items()}))
    print("OUTPUT", len(b), digest(b))


if __name__ == "__main__":
    main()
