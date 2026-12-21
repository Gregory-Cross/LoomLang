#!/usr/bin/env python3
"""Card 0149 bounded documentary checker; does not import or run Loom."""
import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import resource
import sys

CASE_CAP, PREMISE_CAP, MUTATION_CAP = 12, 32, 48
BYTE_CAP = 512 * 1024
MEMORY = 1024 ** 3
PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
OSJ, OSM = "docs/spec/S-CASES.json", "docs/spec/S-CASES.md"
BSJ, BSM = "compiler/fixtures/scope/b-scope.json", "compiler/S-CASE-SCOPE.md"
CAT, DR = "compiler/fixtures/conformance/claims.json", "compiler/DRIVER.md"
PUBLIC = {OSJ, OSM, BSJ, BSM, CAT, DR, "compiler/scope_trace.py",
          "compiler/src/checker.mli", "compiler/src/eval.ml",
          "compiler/src/driver.ml", "compiler/src/value.mli"}
POLICIES = ("ROW1-A O2(a)", "ROW1-A O2(b)", "ROW1-A O1(e)")
DOC = "S-SCOPE-01"

class Invalid(Exception):
    pass

class Capped(Invalid):
    pass

def require(ok, why):
    if not ok:
        raise Invalid(why)

def cap(ok, what):
    if not ok:
        raise Capped(what)

def read(path):
    with path.open("rb") as f:
        raw = f.read(BYTE_CAP + 1)
    cap(len(raw) <= BYTE_CAP, str(path.name) + " input bytes")
    require(not raw.startswith(b"\xef\xbb\xbf"), "unexpected UTF-8 BOM")
    return raw

def pairs(items):
    keys = [k for k, _ in items]
    require(len(set(keys)) == len(keys), "duplicate JSON key")
    return dict(items)

def decode(s):
    return json.loads(s, object_pairs_hook=pairs)

def index(rows, label):
    require(isinstance(rows, list), label + " is not a list")
    cap(len(rows) <= CASE_CAP, label + " case rows")
    mapping = {}
    for row in rows:
        k = row["id"]
        require(k not in mapping, "duplicate ID: " + label + "/" + k)
        mapping[k] = row
    return mapping

def headings(doc, first, last=None):
    start = doc.index(first) + len(first)
    end = doc.index(last, start) if last else len(doc)
    return doc[start:end]

def table(doc, labels):
    # Interpret only the known, bounded tables; never fetch a link target.
    records = []
    for line in doc.splitlines():
        if not re.match(r"^\| `?(?:S-|C4-S)", line):
            continue
        cells = [unescape(cell.strip()).replace(r"\|", "|")
                 for cell in re.split(r"(?<!\\)\|", line)[1:-1]]
        cap(len(records) < CASE_CAP, "Markdown case rows")
        require(len(cells) == len(labels), "bad S-case row width")
        row = dict(zip(labels, cells))
        row["id"] = row["id"].strip("`")
        records.append(row)
    return records

def originals(original_json, original_md):
    oj = index(original_json, "original JSON")
    om = index(table(original_md, ("id", "repair", "readiness", "findings",
                                   "case", "expected", "status")), "original Markdown")
    quote = decode(headings(original_md, "```json\n", "\n```"))
    qm = index(quote["cases"], "original Markdown C4 quotation")
    require(oj.keys() == om.keys(), "original roster mismatch")
    require(len(qm) == 3 and quote["case_count"] == 3 and
            quote["status"] == "NOT RUN" and quote["model_cases_executed"] == 0,
            "quoted C4 counts or status")
    for name, o in oj.items():
        t = om[name]
        require(o.get("label", o.get("claim_label")) == "PROPOSED" and
                "NOT RUN" in o["status"] and "NOT RUN" in t["status"],
                "original label/status: " + name)
        if name not in qm:
            for field in ("case", "expected", "status"):
                require(o[field] == t[field], f"original text differs: {name}/{field}")
            require(t["findings"] == ", ".join(o["findings"]), "original finding field")
        else:
            original_body = {k: v for k, v in o.items()
                             if k not in ("current_review_qualifications", "source_conditions")}
            require(original_body == qm[name], "quoted historical row differs: " + name)
            for side, sort, payload in (("reference", "S", "a"), ("compiled", "N", "b")):
                r = o[side]
                require(r["terminal"] is True and r["status"] == "failed" and
                        r["failure"] == "F" and r["payload"] == {"sort":sort, "value":payload},
                        "C4 quoted terminal structure: " + name + "/" + side)
            is_s02 = name.startswith("C4-S02.")
            for field, chosen in (("requests", [["fixture_request_Q", [7]]] if is_s02 else []),
                                  ("counts", {"u0@activation0":1} if is_s02 else {}),
                                  ("held", ["h0"] if is_s02 else [])):
                require(o["reference"][field] == o["compiled"][field] == chosen,
                        "C4 paired structured documentary field: " + name + "/" + field)
            common = o["source_conditions"]["common_premises"]
            rel = {(p["name"], p["value"]) for p in common["names_relation"]}
            require(len(common["names_relation"]) == 2 and rel == {("a","b"), ("b","a")},
                    "C4 carrier relation declaration")
            require(all(common["semantic_equality_premise"][k] is flag for k, flag in
                        (("a_equals_a", True), ("b_equals_b", True),
                         ("a_equals_b", False), ("b_equals_a",False))),
                    "C4 declared semantic equality table")
            require(o["source_conditions"] == {k: v for k, v in quote.items() if k != "cases"},
                    "quoted historical common premises differ: " + name)
            q = o["current_review_qualifications"]
            require(q["claim_label"] == "INFERENCE", "C4 qualifications' standing")
            for key in ("payload_applicability", "conclusion_scope", "sequence_premise", "execution_status"):
                require(f"INFERENCE — {key}: {q[key]}" in original_md,
                        "quoted current C4 qualification differs: " + key)
    return oj, om, qm

def b_rows(scope, page):
    b = index(scope["cases"], "B JSON")
    m = index(table(headings(page, "## S-case disposition", "## Documentary comparison"),
                    ("id", "runtime", "document", "premise", "b_disposition")), "B page")
    before = headings(page, "## S-case disposition", "| Original ID")
    doc = headings(page, "## Documentary comparison", "## Evaluator rule reverse index")
    return b, m, before, doc

def flat(v):
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, sort_keys=True)

def dotted(obj, selector):
    for key in selector.split("."):
        if not isinstance(obj, dict) or key not in obj:
            return ""
        obj = obj[key]
    return flat(obj)

def evidence(rule, shelves):
    location, cues = rule
    store, _, slot = location.partition(":")
    src = shelves.get(store, "")
    value = dotted(src, slot) if slot else flat(src)
    return all(cue.casefold() in value.casefold() for cue in cues)

def compare(spec, oj, om, qm, scope, page):
    b, m, scope_intro, doc_page = b_rows(scope, page)
    ids = spec.keys()
    defects, tally = [], Counter()
    require(oj.keys() == om.keys() == b.keys() == m.keys() == ids, "four-way roster differs")
    require(len(ids) == CASE_CAP, "expected twelve joined IDs")
    dlist = scope["documentary_results"]
    if len(dlist) != 1:
        defects.append("document:count")
    doc_js = next((d for d in dlist if d.get("id") == DOC), {})
    if doc_js.get("classification") != "documentary" or doc_js.get("result") != "CONSISTENT WITH THE B PROFILE":
        defects.append("document:BJSON:standing")
    if doc_js.get("slice_2") != {"selected_policies": [], "execution": "NOT DONE"}:
        defects.append("document:BJSON:slice2")
    if set(c["decision"] for c in doc_js.get("slice_1", [])) != set(POLICIES) or len(doc_js.get("slice_1", [])) != 3:
        defects.append("document:BJSON:slice1")
    if ("INFERENCE. `S-SCOPE-01` is consistent with the B profile." not in doc_page or
            "Slice 2 execution is **NOT DONE**." not in doc_page):
        defects.append("document:BPAGE:standing")
    if ("12 runtime NOT RUN, zero runtime passes, one documentary result, "
            "zero ordinary fixtures and zero positive rule witnesses from these S cases.") not in doc_page:
        defects.append("document:BPAGE:credit")
    jpol = {d["decision"]: d["policy"] for d in doc_js.get("slice_1", [])}
    for k, policy in jpol.items():
        if f"- `{k}`. {policy}" not in doc_page:
            defects.append("document:cross-view:policy:" + k)
    for name in sorted(ids):
        record, j, md = spec[name], b[name], m[name]
        for field in ("runtime", "premise", "b_disposition"):
            if j.get(field) != md[field]:
                defects.append(f"{name}:cross-view:{field}")
        if name == DOC:
            expected_doc = "[One comparison](#documentary-comparison)"
        else:
            expected_doc = "—"
        if md["document"] != expected_doc:
            defects.append(name + ":BPAGE:document-cell")
        for label, val in (("BJSON", j.get("runtime")), ("BPAGE", md["runtime"])):
            if val != "NOT RUN":
                defects.append(name + ":" + label + ":runtime")
        seen = set()
        cap(len(record["premises"]) <= PREMISE_CAP, name + " premises")
        for p in record["premises"]:
            pid = p["id"]
            require(pid not in seen, "duplicate normalized premise " + name + "/" + pid)
            seen.add(pid)
            tally["premises"] += 1
            forward = {"oj": oj[name], "om": om[name], "qm": qm.get(name, {})}
            reverse = {"bj": j, "bm": md, "bi": scope_intro, "dp": doc_page,
                       "dj": doc_js, "jp": jpol}
            require(bool(p["forward"]) or p.get("extent") == "B_ONLY",
                    "unwitnessed forward premise " + name + "/" + pid)
            if not p["forward"]:
                tally["B_only_supplements"] += 1
            for rule in p["forward"]:
                tally["forward_rules"] += 1
                if not evidence(rule, forward):
                    defects.append(f"{name}:{pid}:forward:{rule[0]}")
            if not p["reverse"]:
                tally["original_only"] += 1
            else:
                tally["reverse_premises"] += 1
            for rule in p["reverse"]:
                tally["reverse_rules"] += 1
                if not evidence(rule, reverse):
                    defects.append(f"{name}:{pid}:reverse:{rule[0]}")
    return defects, dict(sorted(tally.items()))

def metadata(raw, oj, scope, page, md, catalog):
    # Check embedded references only against separately authorised raw bytes.
    h = lambda p: sha256(raw[p]).hexdigest()
    supported = {k: v for k, v in scope["source_sha256"].items() if k in PUBLIC}
    require(len(supported) == 6 and all(h(k) == v for k, v in supported.items()),
            "supported scope source digest differs")
    require(f"Current JSON SHA-256: {h(OSJ)}." in md.splitlines()[0], "original JSON digest in original table")
    require(h(CAT) in page.splitlines()[8] and h(OSJ) in page.splitlines()[15]
            and h(OSM) in page.splitlines()[15], "displayed named supported digest")
    require(catalog["driver_contract_sha256"] == h(DR), "driver contract digest differs")
    for field in ("profile", "meter", "contract_manifest_sha256"):
        key = "name" if field == "profile" else field
        value = catalog[field]
        require(scope["profile"][key] == value and f"`{value}`" in page.splitlines()[7],
                "B profile literal differs: " + field)
    require(scope["subject"] == catalog["base_head"] and page.splitlines()[6].count(scope["subject"]) == 2,
            "historical subject label differs")
    require(all(f"`{v}`" in page.splitlines()[10] for v in scope["disposition"].values()),
            "opaque disposition metadata differs")
    require(f"`{catalog['rules_file_sha256']}`" in page.splitlines()[8],
            "opaque evaluator-rule digest differs")
    chosen = [case for group in catalog["claims"].values() for case in group["cases"]]
    require(len(chosen) == len(set(chosen)) and set(chosen) == catalog["case_clauses"].keys(),
            "catalog selected ID/edge mismatch")
    require(not set(chosen).intersection(oj), "S case credited as ordinary")
    rule_edges = sum(len(c["rules"]) for c in catalog["case_clauses"].values())
    form_edges = sum(len(c["forms"]) for c in catalog["case_clauses"].values())
    require(not set(catalog["documentary"]) & {rule for c in catalog["case_clauses"].values() for rule in c["rules"]},
            "documentary evaluator rule credited as normal")
    require(f"{len(catalog['rules'])} rules and {len(catalog['claims'])} claim groups" in page and
            f"{len(chosen)} selected normal fixtures through {rule_edges} evaluator edges and {form_edges} form edges" in page,
            "page/catalog summary differs")
    require(set(catalog["control_targets"]) == set(catalog["controls"]), "catalog control roster differs")
    tail = headings(page, "## Evaluator rule reverse index")
    planned = sum(line.endswith("PLANNED ([subject](#trace-subject)) |") for line in tail.splitlines())
    require(planned == len(catalog["rules"]) - len(catalog["documentary"]) +
            len({form for c in catalog["case_clauses"].values() for form in c["forms"]}) +
            len(catalog["control_targets"]), "planned link row count differs")
    return {"catalog_groups":len(catalog["claims"]), "catalog_ids":len(chosen),
            "catalog_rules":len(catalog["rules"]), "rule_edges":rule_edges, "form_edges":form_edges,
            "documentary_rule_rows":len(catalog["documentary"]), "controls":len(catalog["controls"]),
            "planned_rows":planned, "ordinary_s_case_selections":0,
            "verified_embedded_digest_occurrences":11}

def edit(value, change):
    old, new = change["old"], change["new"]
    require(value.count(old) == 1 and old != new, "mutation anchor not unique or a no-op: " + old)
    return value.replace(old, new, 1)

def mutate(scope, page, change):
    """Mutate only author memory copies. 'both' changes matched mirrors together."""
    s, m = deepcopy(scope), page
    where = change["where"]
    if where == "rotate":
        s["cases"] = s["cases"][1:] + s["cases"][:1]
        left, sep, rest = m.partition("| `S-SEQ-01`")
        first, lf, rest = rest.partition("\n")
        body, blank, after = rest.partition("\n\n")
        require(bool(sep and lf and blank), "rotation boundary missing")
        return s, left + body + "\n" + sep + first + blank + after
    if where == "duplicate":
        s["cases"][-1] = deepcopy(s["cases"][0])
        return s, m
    if where == "missing":
        s["cases"].pop()
        return s, m
    if where in {"both", "bjson"}:
        row = next(r for r in s["cases"] if r["id"] == change["case"])
        field = change.get("field", "premise")
        row[field] = edit(row[field], change)
    if where in {"bpage", "both", "page-only"}:
        if where == "page-only":
            m = edit(m, change)
        else:
            lines = m.splitlines(keepends=True)
            line = next(i for i, v in enumerate(lines) if v.startswith(f"| `{change['case']}` | "))
            lines[line] = edit(lines[line], change)
            m = "".join(lines)
    if where == "doc-both":
        row = next(r for r in s["documentary_results"][0]["slice_1"] if r["decision"] == change["case"])
        row["policy"] = edit(row["policy"], change)
        m = edit(m, change)
    if where == "class-both":
        s["documentary_results"][0]["classification"] = change["new_class"]
        m = edit(m, change)
    require((s, m) != (scope, page), "mutation did not change a surface")
    return s, m

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True, help="directory with the eleven authorised public files")
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY))
    here = Path(__file__).resolve().parent
    bindings = decode(read(here / "INPUT_BINDINGS.json"))
    require(bindings["commit"] == PIN, "wrong base commit in input bindings")
    pins = {x["path"]: x["sha256"] for x in bindings["files"]}
    require(pins.keys() == PUBLIC and len(bindings["files"]) == len(PUBLIC), "input allowlist")
    raw = {p: read(args.inputs / p) for p in sorted(PUBLIC)}
    require(all(sha256(content).hexdigest() == pins[p] for p, content in raw.items()), "public pin digest mismatch")
    orig_md, page = (raw[p].decode("utf-8", errors="strict") for p in (OSM, BSM))
    oj, om, qm = originals(decode(raw[OSJ]), orig_md)
    scope, catalog = decode(raw[BSJ]), decode(raw[CAT])
    print(json.dumps({"public_pins":len(pins), **metadata(raw, oj, scope, page, orig_md, catalog)}, sort_keys=True))
    spec = index(decode(read(here / "PREMISES.json"))["cases"], "premise registry")
    base, tally = compare(spec, oj, om, qm, scope, page)
    require(not base, "baseline semantic mismatches: " + ", ".join(base))
    print(json.dumps({"four_way_join":len(spec), "original_c4_quote_matches":len(qm),
                      "B_runtime_NOT_RUN":len(spec), "runtime_passes":0, "documentary_results":1,
                      "baseline_semantic_mismatches":len(base), **tally}, sort_keys=True))
    mutations = decode(read(here / "MUTATIONS.json"))["mutations"]
    cap(len(mutations) <= MUTATION_CAP, "mutation count")
    mutation_ids, covered = set(), set()
    passes = identity_preserving_detections = 0
    for case in mutations:
        require(case["id"] not in mutation_ids, "duplicate control ID")
        mutation_ids.add(case["id"])
        s, m = mutate(scope, page, case)
        try:
            errors, _ = compare(spec, oj, om, qm, s, m)
        except Invalid as e:
            if isinstance(e, Capped):
                raise
            errors = ["roster: " + str(e)]
        shape, display, _, _ = (None, None, None, None)
        try:
            shape, display, _, _ = b_rows(s, m)
            same_ids = shape.keys() == display.keys() == oj.keys()
        except Invalid as e:
            if isinstance(e, Capped):
                raise
            same_ids = False
        for expected in case["expect"]:
            require(any(expected in issue for issue in errors), f"{case['id']}: missed {expected}: {errors}")
        if not case["expect"]:
            require(not errors, f"{case['id']}: unexpected rejection: {errors}")
        require(same_ids is case["id_check_passes"], f"{case['id']}: ID-only prediction changed")
        if case["expect"] and same_ids:
            identity_preserving_detections += 1
        if case.get("primary"):
            covered.add(case["case"])
        passes += 1
        print(json.dumps({"control":case["id"], "id_only_check_pass":same_ids, "diagnostics":errors}, sort_keys=True))
    require(covered == spec.keys(), "missing one diagnostic mutation per case")
    print(json.dumps({"control_predictions_met":passes, "case_specific_primary_mutations":len(covered),
                      "id_preserving_detected_mutations":identity_preserving_detections,
                      "case_cap":CASE_CAP, "premise_cap":PREMISE_CAP, "mutation_cap":MUTATION_CAP,
                      "maximum_observed_premises":max(len(c["premises"]) for c in spec.values()),
                      "repository_execution":"NOT RUN", "memory_ceiling_bytes":MEMORY}, sort_keys=True))

if __name__ == "__main__":
    try:
        main()
    except Capped as exc:
        print(f"CAPPED: {exc}", file=sys.stderr)
        sys.exit(2)
    except (Invalid, KeyError, OSError, ValueError, TypeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
