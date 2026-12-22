"""Match independent hand bytes to the frozen printer sample.

Nothing imports printer/cases, reads native captures, or validates general E3.
The ground check only applies to this single-definition, local/let subset.
"""
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
OBSERVERS = ("ordinary", "linked-exact")


def read_file(relative, cap):
    path = HERE / relative
    assert path.stat().st_size <= cap, ("CAPPED", relative)
    content = path.read_bytes()
    assert len(content) <= cap, ("CAPPED", relative)
    return content


def unique(members):
    row = {}
    for k, v in members:
        assert k not in row, ("duplicate name", k)
        row[k] = v
    return row


def decode(data):
    return json.loads(data, object_pairs_hook=unique)


def document(start):
    return decode(read_file(Path("proposed") / (start + ".json"), 16384))


def grounds(doc, mode):
    """Subset of E3:75–110; determine reasons independently of model state."""
    assert doc["context"]["descriptors"]["profile"] == "a3a-pair"
    assert doc["context"]["export"] == "b"
    assert doc["builtin_pool"] == []
    assert len(doc["offered"]) == 1
    assert len(doc["program"]["definitions"]) == 1
    assert all(type(n) is int and n >= 0 for n in doc["pool"].values())
    assert all(ref in doc["pool"] for ref in doc["admissions"].values())
    assert all(type(n) is int and n >= 0 for n in doc["grant"].values())
    top = doc["program"]["entry"]
    rules = doc["program"]["definitions"]
    function = rules[top]
    root = function["root"]
    params = {top + "." + param for param in function["parameters"]}
    assert len(params) == 1
    sites = function["sites"]
    assert set(n[0] for n in sites.values()) <= {"local", "let"}
    seen = set()

    def visit(site, binders):
        assert site not in seen and len(seen) < 8
        seen.add(site)
        node = sites[site]
        if node[0] == "local":
            assert len(node) == 2 and node[1] in binders
        else:
            assert len(node) == 3
            visit(node[1], binders)
            visit(node[2], binders | {top + "." + site})
    visit(root, params)
    assert seen == sites.keys()

    out = []

    def ground(category, cause, kind, **locus):
        out.append(dict(category=category, cause=cause, detail=cause,
                        phase="pre-entry", locus={"kind": kind, **locus},
                        subject={"kind": "program", "program": doc["context"]["program"]}))

    if set(doc["grant"]) < {"W", "C"}:
        ground("configuration", "missing-required-grant", "export", export="b")
    definition, site, count = doc["selection"]
    if mode == "linked-exact":
        fields = {"selection": doc["selection"]}
        if count == 0:
            ground("configuration", "visit-zero", "selection", **fields)
        if definition != top or (site != "entry" and site not in sites):
            ground("configuration", "unknown-occurrence", "selection", **fields)
        elif site != "entry" and sites[site][0] == "let":
            ground("admission", "structural-selection", "selection", **fields)
    if any(h not in doc["admissions"] for h in doc["offered"]):
        ground("admission", "unadmitted-handle", "handle",
               admission_map=doc["context"]["admission_map"], offered=doc["offered"])
    defined = set()
    for i, (name, _count) in enumerate(doc["declarations"]):
        if name in {"truth", "order", "option"}:
            cause = "built-in-choice-redeclared"
        elif name in defined:
            cause = "duplicate-choice-declaration"
        else:
            cause = None
        if cause is not None:
            ground("admission", cause, "declaration", declaration_position=i)
            out[-1]["choice"] = name
        defined.add(name)
    return out



def mutation_ledger(baseline):
    data = decode(read_file("MUTATION-RESULTS.json", 1_048_576))
    rows = data["rows"]
    assert len(rows) <= 128, "CAPPED: mutation count"
    assert len({r["id"] for r in rows}) == len(rows)
    received, changed_core, order_only, not_reached = set(), set(), set(), set()
    historical_received, historical_core = set(), set()
    demands = set()
    offered_count = witnesses = 0
    for row in rows:
        name = row["id"]
        demands.add(row["demand"])
        assert len(row["reached"]) <= len(baseline)
        again = set()
        flags = set()
        for start, observer, reaches, attrs in row["reached"]:
            assert (start, observer) in baseline and (start, observer) not in again
            assert type(reaches) is int and reaches > 0
            assert set(attrs) <= {"wire-model", "public-core-or-entry", "exit-or-stderr", "artificial-order"}
            if set(attrs) & {"wire-model", "exit-or-stderr"}:
                received.add(name)
                if start.startswith("B6/"):
                    historical_received.add(name)
            if "public-core-or-entry" in attrs:
                changed_core.add(name)
                if start.startswith("B6/"):
                    historical_core.add(name)
            flags.update(attrs)
            again.add((start, observer))
        if not again:
            not_reached.add(name)
        if flags == {"artificial-order"}:
            order_only.add(name)
        leading = row["first"]
        assert bool(leading) == bool(flags)
        if not leading:
            continue
        ident = leading["id"], leading["observer"]
        delta = leading["changing"]
        assert any((a, b) == ident and p == delta for a, b, _, p in row["reached"])
        offset = leading["first_byte"]
        if offset is None:
            assert "wire-model" not in delta
            continue
        assert "wire-model" in delta
        start = max(0, offset - 10)
        absolute = bytes.fromhex(baseline[ident]["stdout_hex"])
        left = bytes.fromhex(leading["ordinary_model"])
        right = bytes.fromhex(leading["perturbed_model"])
        assert left == absolute[start:offset + 16]
        i = offset - start
        assert left[:i] == right[:i] and left[i:i+1] != right[i:i+1]
        witnesses += 1
        if not ident[0].startswith(("B6/", "M")):
            offered_count += 1

    binding = data["summary"]
    assert binding["observations_per_mutant"] == len(baseline)
    assert binding["mutants"] == len(rows)
    assert binding["runs"] == len(baseline) * len(rows)
    assert binding["demand_ids"] == sorted(demands) == [f"D{i:02}" for i in range(1, 22)]
    assert binding["with_changed_received_evidence"] == len(received)
    assert binding["with_changed_core"] == len(changed_core)
    assert binding["with_changed_historical_received_model"] == len(historical_received)
    assert binding["with_changed_historical_core"] == len(historical_core)
    assert binding["with_changed_order_only"] == sorted(order_only) == ["F64"]
    assert binding["not_reached"] == sorted(not_reached) == ["F71"]
    by_id = {r["id"]: r for r in rows}
    for mid, start in [("F24", "H05"), ("F25", "H04"), ("F29", "H05"), ("F31", "H04")]:
        found = {(a, b): c for a, b, _, c in by_id[mid]["reached"]}
        flags = found[start, "ordinary"]
        assert "wire-model" in flags and baseline[start, "ordinary"]["exit"] == 0
        assert ("public-core-or-entry" in flags) == (mid != "F31")
    quote_rows = by_id["F09"]["reached"]
    assert quote_rows and {x[0] for x in quote_rows} == {"M05"}
    print(f"Ledger: {len(rows)} mutations, {len(baseline)} observations, {len(received)} received-model differences; {len(demands)} demand labels.")
    print(f"Checked {witnesses} first-byte evidence windows against original model wire; {offered_count} of these are newly proposed offers.")
    print("Healthy H05/H04 distinguish F24/F25/F29; H04 F31 changes modeled access bytes only. F09 reaches only artificial M05.")


def main():
    hand = read_file("HAND-DERIVATIONS.md", 32768)
    exact, inner = re.findall(rb"```jsonl\n(.*?)```", hand, flags=re.S)
    e_lines = exact.splitlines(keepends=True)
    h_lines = inner.splitlines()
    assert len(e_lines) == len(h_lines) == 8
    lines = read_file("BASELINE.jsonl", 1_048_576).splitlines()
    assert len(lines) <= 300, "CAPPED: baseline rows"
    rows = {(row["id"], row["observer"]): row for row in map(decode, lines)}
    assert len(rows) == len(lines)
    for expect in e_lines:
        parsed = decode(expect)
        start, obs = parsed["start"], parsed["observer"]
        row = rows[start, obs]
        assert bytes.fromhex(row["stdout_hex"]) == expect, (start, obs, "wire")
        assert row["exit"] == 0 and not row["stderr_hex"]
        assert grounds(document(start), obs) == [parsed["report"]], (start, obs, "input ground")
        for other in OBSERVERS:
            if start in {"E03", "E04", "E05"} and other == "ordinary":
                assert grounds(document(start), other) == [], (start, "ordinary select-only control")
    hkeys = [("H01", "ordinary"), ("H01", "linked-exact")]
    hkeys += [(f"H{i:02}", "linked-exact") for i in range(2, 8)]
    for key, expect in zip(hkeys, h_lines, strict=True):
        row = rows[key]
        assert row["exit"] == 0
        assert bytes.fromhex(row["projection_bytes_hex"]) == expect, (key, "object bytes")
        # Also check direct containment as actual terminal bytes, not a separately
        # re-encoded view. Don't compare the unbound outer fields to a wire oracle.
        stream = bytes.fromhex(row["stdout_hex"])
        assert stream.endswith(b"\n")
        term = stream.splitlines()[-1]
        boundary = rb'"projection":' + re.escape(expect) + rb'(?=[,}])'
        assert len(re.findall(boundary, term)) == 1, (key, "projection writer bytes")
        assert decode(term)["projection"] == decode(expect), (key, "parsed projection")
    h08 = rows["H08", "linked-exact"]["terminal"]["projection"]
    assert h08["available"] == [8, 4] and h08["selected_debit"] == [0, 0]
    assert set(h08["stop"]) == {"axis"} and h08["stop"]["axis"] == "work"
    assert "result" not in h08 and "failure" not in h08
    assert len(grounds(document("E09"), "linked-exact")) == 2
    assert len(grounds(document("E09"), "ordinary")) == 1
    assert rows["E09", "linked-exact"]["exit"] == 2 and not rows["E09", "linked-exact"]["stdout_hex"]
    print("E3-d: 8/8 full singleton stdout lines match the hand bytes; 8/8 raw inputs independently have the stated ground.")
    print("E3-e: 8/8 hand projection components match the actual modeled terminal bytes, of which 4/8 use conditional REF typography.")
    print("H08 logical work and fallback fields match. E03–E05 ordinary derive no ground; E09 linked has 2 grounds and void stdout, ordinary has 1.")
    mutation_ledger(rows)
    print("No native output, general pre-entry decision, successful full E3-e wire oracle, or private REF byte oracle tested.")


if __name__ == "__main__":
    main()
