"""Single-site paper countermodels. Run from this directory: ulimit -v 1048576; python -B mutation.py."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import resource
from time import perf_counter_ns
import sys

import model
from extra_cases import extra
from hand_cases import suite


def specs():
    # id, requirement inventory row, one real source replacement, executable countermodel
    return [
        ("m01", "D01", 'need(key is None or key == bare_key,', 'need(True,'),
        ("m02", "D02", 'need(len(raw) > 1 and raw.find(b"\\n") == len(raw) - 1, "frame")\n    try:\n        source = raw[:-1].decode("utf-8", errors="strict")',
         'need(bool(raw), "frame")\n    try:\n        source = raw.rstrip(b"\\n ").decode("utf-8", errors="strict")'),
        ("m03", "D03", 'source = raw[:-1].decode("utf-8", errors="strict")',
         'import unicodedata\n        source = unicodedata.normalize("NFC", raw[:-1].decode("utf-8", errors="strict"))'),
        ("m04", "D04", 'source, object_pairs_hook=names, parse_int=integer,',
         'source, strict=False, object_pairs_hook=names, parse_int=integer,'),
        ("m05", "D05", 'need("\\\\" not in source, "escaped-input")', 'need(True, "escaped-input")'),
        ("m06a", "D06", 'need(not s.startswith("-"), "natural-token")', 'need(True, "natural-token")'),
        ("m06b", "D06", 'parse_float=bad_number, parse_constant=bad_number,',
         'parse_float=lambda s: 0, parse_constant=bad_number,'),
        ("m06c", "D06", 'need(type(x) is not bool, "boolean-token")', 'need(True, "boolean-token")'),
        ("m07", "D07", 'need(k not in result, "duplicate-object-member", (k,))',
         'need(True, "duplicate-object-member", (k,))'),
        ("m08", "D08", 'need(c["export"] == "b" and c["scope"] == "serial-root",',
         'need(c["scope"] == "serial-root",'),
        ("m09", "D09", 'need(k not in doc, "forbidden-field", (k,))', 'doc.pop(k, None)'),
        ("m10", "D10", 'strings(doc["offered"]) and len(doc["offered"]) == 1', 'strings(doc["offered"]) and len(doc["offered"]) >= 1'),
        ("m11", "D11", 'obj(grant) and grant.keys() <= {"W", "C"} and all(map(nat, grant.values()))',
         'obj(grant) and all(map(nat, grant.values()))'),
        ("m12", "D12", 'need(selection(doc["selection"]),', 'need(True,'),
        ("m13", "D13", 'need(obj(doc["pool"]) and p in doc["pool"], "dangling-admission",', 'need(True, "dangling-admission",'),
        ("m14", "D14", 'need(obj(doc["pool"]) and p in doc["pool"], "dangling-builtin",', 'need(True, "dangling-builtin",'),
        ("m15", "D15", 'raise Invalid("pool-entry-form", at)', 'nodes[key] = ("tuple", ())'),
        ("m16a", "D16", 'w > 0 and string(s) and len(s) == w', 'w > 0 and string(s)'),
        ("m16b", "D16", 'need(w == 1 or s[-1] == "1", "binary-high-digit", at)', 'need(True, "binary-high-digit", at)'),
        ("m17", "D17", 'need(all(k in nodes for k in slots(v)), "dangling-pool", ("pool", key))',
         'need(True, "dangling-pool", ("pool", key))'),
        ("m18", "D18", 'raise Invalid("pool-cycle", ("pool", k))', 'return -2'),
        ("m19", "D19", 'need(shape not in content, "duplicate-pool-content", ("pool", k))',
         'need(True, "duplicate-pool-content", ("pool", k))'),
        ("m20", "D20", 'and string(row[0]) and nat(row[1]) for row in ds', 'and string(row[0]) for row in ds'),
        ("m21", "D21", 'need(seen == sites.keys(), "disconnected-site", prefix)',
         'need(seen == sites.keys() or doc["context"]["descriptors"]["profile"] == "a3a-pair", "disconnected-site", prefix)'),
        ("m22a", "D22", 's.keys() == {"selection", "after", "cause"}', '{"selection", "after", "cause"} <= s.keys()'),
        ("m22b", "D22", 's["after"] in PHASES and string(s["cause"])', 'string(s["cause"])'),
        ("m23a", "D23", 'need(v > 0, "schedule-visit",', 'need(True, "schedule-visit",'),
        ("m23b", "D23", 'need(target(entry, defs, d, o) == "priced", "schedule-target",', 'need(True, "schedule-target",'),
        ("m24", "D24", 'raise OutsidePaperDomain("profile dispatched on a non-E3 route")', 'ds["profile"] = "a3b-pair"'),
        ("m27a", "W01", 'need(string(defn["root"]) and defn["root"] in sites, "unknown-root", prefix)',
         'if string(defn["root"]) and defn["root"] not in sites and sites:\n                defn["root"] = next(iter(sites))\n            need(string(defn["root"]) and defn["root"] in sites, "unknown-root", prefix)'),
        ("m27b", "W01", 'need("root" in definitions[entry] and len(definitions[entry]["parameters"]) == 1,',
         'need(len(definitions[entry]["parameters"]) == 1,'),
        ("m28a", "W02", 'return string(x) and "." not in x', 'return string(x)'),
        ("m28b", "W02", 'need(not set(parms).intersection(sites), "parameter-site-collision", prefix)',
         'need(True, "parameter-site-collision", prefix)'),
        ("m29a", "W03", 'need(len(matches) == 1, "local-resolution", at)', 'need(len(matches) <= 1, "local-resolution", at)'),
        ("m29b", "W03", 'need(len(matches) == 1, "local-resolution", at)', 'need(bool(matches), "local-resolution", at)'),
        ("m30a", "W04", 'walk(n[1], scope)\n                walk(n[2], scope | binder)',
         'walk(n[1], scope | binder)\n                walk(n[2], scope | binder)'),
        ("m30b", "W04", 'walk(n[4], scope)\n            else:',
         'walk(n[4], scope | {(f"{d}.{o}.b{i}", "arm", (d, o, i)) for i, _ in enumerate(n[3])})\n            else:'),
        ("m31", "W05", 'for j, (_, body) in enumerate(n[3]):',
         'for j, body in n[3]:'),
        ("m32a", "W06", 'walk(rule["body"], vars_here)', 'walk(rule["body"], vars_here | parms)'),
        ("m32b", "W06", '(f"{d}.r{i}.{pat[1]}", "rule", (d, i, pat[1]))',
         '(f"{d}.r0.{pat[1]}", "rule", (d, i, pat[1]))'),
        ("m33a", "W07", 'need(n[1] in definitions, "unknown-call-target",', 'need(True, "unknown-call-target",'),
        ("m33b", "W07", 'need(n[1] not in definitions or len(n[2]) == len(definitions[n[1]]["parameters"]),',
         'need(True,'),
        ("m33c", "W07", 'need(bool(node[2]), "positive-call-arity", at)', 'need(True, "positive-call-arity", at)'),
        ("m34a", "W08", 'need(all(c in sites for c in desc), "dangling-child", at)', 'desc = [c for c in desc if c in sites]'),
        ("m34b", "W08", 'need(n[1] in pool, "dangling-literal", at)', 'need(True, "dangling-literal", at)'),
        ("m35a", "W09", 'need(o not in active, "site-cycle", at)', 'need(True, "site-cycle", at)'),
        ("m35b", "W09", 'need(o not in seen, "shared-site", at)', 'need(True, "shared-site", at)'),
        ("m35c", "W09", 'need(seen == sites.keys(), "disconnected-site", prefix)', 'need(True, "disconnected-site", prefix)'),
        ("m36", "W10", 'if k == "prim" and cs[0] == cs[1]:', 'if False and k == "prim" and cs[0] == cs[1]:'),
        ("m37", "W11", 'need("entry" not in sites, "reserved-entry-occurrence", prefix)', 'need(True, "reserved-entry-occurrence", prefix)'),
        ("m38a", "W12", 'OPERATORS = {"add", "sub", "compare"}', 'OPERATORS = {"add", "sub", "compare", "divmod"}'),
        ("m38b", "W12", 'strings(node[2]) and len(node[2]) == 2, "primitive-positions"', 'strings(node[2]) and len(node[2]) >= 2, "primitive-positions"'),
        ("m38c", "W12", 'need(len(p[3]) <= 1, "pattern-payload-arity", at)', 'need(True, "pattern-payload-arity", at)'),
        ("m39", "W13", 'need(n[1] in pool, "dangling-literal", at)', 'need(n[1] in pool or d != entry, "dangling-literal", at)'),
        ("m40", "W14", 'shape = ("tuple", tuple(intern(child) for child in v[1]))',
         'shape = ("tuple", tuple(sorted(intern(child) for child in v[1])))'),
        ("m41a", "G01", 'if doc["grant"].keys() != {"W", "C"}:',
         'if all(k not in doc["grant"] for k in ("W", "C")):'),
        ("m41b", "G01", 'if doc["grant"].keys() != {"W", "C"}:', 'if not all(doc["grant"].get(k) for k in ("W", "C")):'),
        ("m42", "G02", 'if h not in doc["admissions"]:\n        out.append',
         'if False and h not in doc["admissions"]:\n        out.append'),
        ("m43a", "G03", 'if v == 0:\n            out.append', 'if False and v == 0:\n            out.append'),
        ("m43b", "G03", 'if observer == "linked-exact":\n        d, o, v = doc["selection"]',
         'if observer in {"ordinary", "linked-exact"}:\n        d, o, v = doc["selection"]'),
        ("m44", "G04", 'if t == "unknown":\n            out.append', 'if False and t == "unknown":\n            out.append'),
        ("m45", "G05", 'return "priced" if d == entry else "structural"', 'return "priced"'),
        ("m46a", "G06", 'if c in BUILTIN:\n            out.append', 'if False and c in BUILTIN:\n            out.append'),
        ("m46b", "G06", 'if c in by_name:\n            out.append', 'if False and c in by_name:\n            out.append'),
        ("m47", "G07", 'row[0] if len(row) == 1 and c not in BUILTIN else None', 'row[0]'),
        ("m48", "G08", 'if name not in choices or choices[name] not in {None, stored}:', 'if name not in choices:'),
        ("m49a", "G09", 'if j >= stored:', 'if choices.get(name) is not None and j >= choices[name]:'),
        ("m49b", "G09", 'for child in slots(v):\n            root_walk(child, loc, path)',
         'for child in (() if v[0] == "case" and v[1] not in choices else slots(v)):\n            root_walk(child, loc, path)'),
        ("m50a", "G10", 'path_count = 0\n\n    def root_walk(label, loc, prior=()):\n        nonlocal path_count',
         'path_count = 0\n    visited_root_labels = set()\n\n    def root_walk(label, loc, prior=()):\n        nonlocal path_count\n        if label in visited_root_labels:\n            return\n        visited_root_labels.add(label)'),
        ("m50b", "G10", 'for r in doc["builtin_pool"]:\n        root_walk(r,', 'for r in []:\n        root_walk(r,'),
        ("m50c", "G10", 'if node[0] == "literal":\n                r = node[1]', 'if node[0] == "literal" and d == entry:\n                r = node[1]'),
        ("m51a", "G11", 'out.append(ground("admission", "undeclared-choice", loc, choice=c_name, alternative=j))',
         'pass'),
        ("m51b", "G11", 'elif choices[c_name] is not None and j >= choices[c_name]:\n                    out.append',
         'elif False and choices[c_name] is not None and j >= choices[c_name]:\n                    out.append'),
        ("m52", "G12", 'if c_name not in choices:\n                    out.append(ground("admission", "undeclared-analysis-choice"',
         'if False and c_name not in choices:\n                    out.append(ground("admission", "undeclared-analysis-choice"'),
        ("m53a", "G13", 'if j in prior:\n                        out.append', 'if False and j in prior:\n                        out.append'),
        ("m53b", "G13", 'if size is not None and j >= size:', 'if False and size is not None and j >= size:'),
        ("m54", "G14", 'if size is not None and fallback is None and sum(j < size for j in prior) < size:',
         'if False and size is not None and fallback is None and sum(j < size for j in prior) < size:'),
        ("m55", "G15", 'if not defi["rules"]:\n                out.append', 'if False and not defi["rules"]:\n                out.append'),
        ("m56a", "G16", 'if observed != expected:', 'if False and observed != expected:'),
        ("m56b", "G16", 'expected=expected, observed=observed))\n                prior = set()',
         'expected=expected, observed=observed))\n                    continue\n                prior = set()'),
        ("m57", "G17", 'if pat[1] in prior:', 'if False and pat[1] in prior:'),
        ("m58a", "G18", 'out.append(ground("admission", "undeclared-pattern-choice", loc,\n                                                  choice=c_name))',
         'pass'),
        ("m58b", "G18", 'elif choices[c_name] is not None and j >= choices[c_name]:\n                                out.append',
         'elif False and choices[c_name] is not None and j >= choices[c_name]:\n                                out.append'),
        ("m59a", "G19", 'if c["descriptors"]["profile"] == "a3a-pair":\n                    out.append',
         'if c["descriptors"]["profile"] == "a3a-pair" and d == entry:\n                    out.append'),
        ("m59b", "G19", 'if c["descriptors"]["profile"] == "a3a-pair":\n                out.append',
         'if False and c["descriptors"]["profile"] == "a3a-pair":\n                out.append'),
        ("m60", "G20", 'if t == "case":\n                _, c_name, j, _ = node',
         'if t == "case":\n                if defi["sites"][node[3]][0] == "case":\n                    out.append(ground("profile", "old-formation-screen", locus("occurrence", definition=d, occurrence=o)))\n                _, c_name, j, _ = node'),
        ("m61", "R01", 'schedule(doc, entry, defs)\n        grounds, choices, visits = all_grounds(doc, observer, declarations, pool, entry, defs, patterns)',
         'grounds, choices, visits = all_grounds(doc, observer, declarations, pool, entry, defs, patterns)\n        if not grounds:\n            schedule(doc, entry, defs)'),
        ("m62", "R02", 'if len(grounds) >= 2:', 'if False and len(grounds) >= 2:'),
        ("m63", "R03", '**g, "detail": g["cause"], "phase": "pre-entry",', '**g, "detail": "refused", "phase": "pre-entry",'),
        ("m64", "R04", 'count=stored, path=list(path))', 'count=stored, path=[label])'),
        ("m65", "R05", 'enumerate(patterns[d, i], 1)', 'enumerate(patterns[d, i])'),
        ("m66", "R06", 'ensure_ascii=False, sort_keys=True,', 'ensure_ascii=False, sort_keys=False,'),
        ("m66b", "R06", 'ensure_ascii=False, sort_keys=True,', 'ensure_ascii=True, sort_keys=True,'),
        ("m67", "R07", 'if len(grounds) >= 2:', 'early = live_operand_analysis(entry, defs, children)\n        if early is not None:\n            return {"verdict": "post-ground-screen", "exit": 2, "canonical": "", "model_locus": early}\n        if len(grounds) >= 2:'),
        ("m68a", "S01", 'ready = [entry]', 'ready = list(defs)'),
        ("m68b", "S01", 'ready.append(n[1])', 'pass'),
        ("m69a", "S02", 'if all(p[0] == "var" for p in rule["patterns"]):\n                    break',
         'if False and all(p[0] == "var" for p in rule["patterns"]):\n                    break'),
        ("m69b", "S02", 'live_roots.append(rule["body"])\n                if all(p[0] == "var" for p in rule["patterns"]):\n                    break',
         'if all(p[0] == "var" for p in rule["patterns"]):\n                    break\n                live_roots.append(rule["body"])'),
        ("m70a", "S03", 'peeled = v["sites"][peeled][2]', 'peeled = v["sites"][peeled][1]'),
        ("m70b", "S03", 'enumerate(children[d][o]):', 'enumerate(children[d][o][:1]):'),
        ("m70c", "S03", 'if v["sites"][peeled][0] == "case_of":',
         'if v["sites"][peeled][0] == "call" and "root" in defs[v["sites"][peeled][1]] and defs[v["sites"][peeled][1]]["sites"][defs[v["sites"][peeled][1]]["root"]][0] == "case_of":\n                    return d, o, pos, peeled\n                if v["sites"][peeled][0] == "case_of":'),
        ("m71", "S04", 'if n[0] not in {"prim", "get", "length"}:',
         'if n[0] not in {"prim", "get", "length", "tuple", "call", "case"}:'),
        ("e01", "W14/R05", 'for d, defi in defs.items():\n        for o, node in defi["sites"].items():\n            if node[0] == "literal":',
         'for d, defi in reversed(list(defs.items())):\n        for o, node in reversed(list(defi["sites"].items())):\n            if node[0] == "literal":'),
        ("e02", "R07", 'hit = live_operand_analysis(entry, defs, children)',
         'hit = (None if doc["context"]["descriptors"]["profile"] == "a3a-pair" else live_operand_analysis(entry, defs, children))'),
        ("e03", "G13/R03", 'if j in prior:\n                        out.append',
         'if j in prior and size is None:\n                        extras["count"] = 0\n                    if j in prior:\n                        out.append'),
    ]


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def public(result):
    if result.get("verdict") == "unexpected-countermodel-error":
        return {"countermodel_error": result["error"]}
    return {
        "entry_allowed": result["verdict"] == "accept-to-entry",
        "admission_exit": result["exit"],
        "canonical": result["canonical"],
        "exact_ground_count": result.get("count"),
    }


def parse_status(r):
    return r["verdict"] + (f"/{r['count']}" if "count" in r else "") + (
        f"/{r['record']['report']['cause']}" if "record" in r else "") + (
         f"/{r['model_diagnostic']}" if "model_diagnostic" in r else "")


def compare(expected, actual):
    return {k: {"expected": v, "actual": actual.get(k)} for k, v in expected.items() if actual.get(k) != v}


def main():
    started = utc()
    t0 = perf_counter_ns()
    cwd = Path(__file__).resolve().parent
    source = (cwd / "model.py").read_text(encoding="utf-8")
    frozen = json.loads((cwd / "HAND-VERDICTS.json").read_text())
    hands = list(suite())
    add = list(extra())
    corpus = [*hands, *add]
    assert len(corpus) == len({row[0] for row in corpus})
    assert len(frozen) == len(hands)
    assert all((row[0], row[2], row[3], row[4]) ==
               (f["id"], f["observer"], f["purchase_key"], f["expected"])
               for row, f in zip(hands, frozen))
    bound = resource.getrlimit(resource.RLIMIT_AS)
    assert 0 < bound[0] <= 1073741824
    baseline = {}
    outcomes = []
    for label, raw, obs, key, expected, why in corpus:
        got = model.read(raw, obs, key)
        basis = compare(expected, got)
        outcomes.append({"id": label, "observer": obs, "key": key, "input_sha256": sha256(raw).hexdigest(),
                         "input_bytes": len(raw), "expected": expected, "actual": got, "differences": basis})
        if basis:
            raise SystemExit(f"{label} baseline mismatch: {basis}")
        baseline[label] = got
    records = []
    for name, row, needle, replacement in specs():
        count = source.count(needle)
        if count != 1:
            raise SystemExit(f"{name}: replacement anchors {count}, expected 1")
        changed_source = source.replace(needle, replacement, 1)
        env = {"__name__": name}
        compile_model = compile(changed_source, f"<{name} bounded paper mutant>", "exec")
        exec(compile_model, env)
        public_hits, model_hits, crashes = [], [], []
        for label, raw, obs, key, expected, _ in corpus:
            try:
                got = env["read"](raw, obs, key)
            except Exception as exc:
                crashes.append({"id": label, "type": type(exc).__name__, "message": str(exc)})
                continue
            orig = baseline[label]
            if got != orig:
                info = {"case": label, "from": parse_status(orig), "to": parse_status(got)}
                fields = sorted(k for k in (got.keys() | orig.keys()) if got.get(k) != orig.get(k))
                info["changed_fields"] = fields
                if public(got) != public(orig):
                    info["first_observable"] = {
                        k: {"from": public(orig).get(k), "to": public(got).get(k)}
                        for k in public(orig).keys() if public(orig).get(k) != public(got).get(k)}
                    public_hits.append(info)
                else:
                    model_hits.append(info)
        each = {"mutation": name, "inventory_row": row, "source_sha256": sha256(changed_source.encode()).hexdigest(),
                "public_differences": len(public_hits), "model_only_differences": len(model_hits),
                "crashes": crashes, "first_public": public_hits[0] if public_hits else None,
                "first_model_only": model_hits[0] if model_hits else None,
                "affected_cases": [r["case"] for r in public_hits]}
        records.append(each)
    seconds = (perf_counter_ns() - t0) / 1_000_000_000
    summary = {
        "started_utc": started, "ended_utc": utc(), "elapsed_seconds": seconds,
        "python": sys.version.split()[0], "mode": "serial, bounded paper model only",
        "rlimit_as_bytes": list(bound), "peak_rss_linux_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "hand_count": len(hands), "additional_targeted_count": len(add),
        "accepted_baseline_count": len(baseline), "classification": dict(Counter(r["verdict"] for r in baseline.values())),
        "largest_offered_document_bytes": max(map(lambda row: len(row[1]), corpus)),
        "mutants": len(records), "mutant_replays": len(records)*len(corpus),
        "mutants_publicly_distinguished": sum(bool(r["public_differences"]) for r in records),
        "mutants_model_only": sum(not r["public_differences"] and bool(r["model_only_differences"]) for r in records),
        "mutants_no_observed_difference": sum(not r["public_differences"] and not r["model_only_differences"] for r in records),
        "mutants_with_crashes": sum(bool(r["crashes"]) for r in records),
    }
    output = cwd / "logs"
    output.mkdir(exist_ok=True)
    out = {"baseline.jsonl": outcomes, "mutation.jsonl": records,
           "corpus.jsonl": [{"id": id_, "bytes_utf8": raw.decode("utf-8"),
                            "observer": obs, "key": key, "hand_or_targeted": ("hand" if id_[0]=="H" else "targeted"),
                            "reason": note} for id_, raw, obs, key, _, note in corpus]}
    for filename, rows in out.items():
        with (output / filename).open("w", encoding="utf-8", newline="\n") as fp:
            for x in rows:
                fp.write(json.dumps(x, ensure_ascii=False, separators=(",", ":"))+"\n")
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    for r in records:
        primary = r["first_public"] or r["first_model_only"] or {}
        print(r["mutation"], r["inventory_row"], f'p={r["public_differences"]}',
              f'm={r["model_only_differences"]}', f'crash={len(r["crashes"])}',
              primary.get("case", "-"), primary.get("from", "-"), primary.get("to", "-"))
    if summary["mutants_with_crashes"]:
        raise SystemExit("countermodel crash; inspect and do not count as detected")


if __name__ == "__main__":
    main()
