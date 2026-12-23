"""Say for each member path of census.py what settles it: a page line, a page line for the name alone, or a sentence S-n of SILENCES.md.

usage: python3 -B classify.py PATHS.tsv OUT.tsv
E3 = editions/E3/EDITION.md, R3 = E3/REFERENCE.md, E2 = editions/E2/EDITION.md, PI = PROGRAM-INPUT.md. Status: page, name (the rest is in S-n), unsaid."""
import collections, sys
UNDER = [   # first rule whose key is a segment of the path wins, from the innermost outwards
    ("digit_reads", "S-10"), ("width_evidence", "S-10"), ("natural_add_price", "S-7"), ("natural_sub_price", "S-7"), ("b8_price", "S-7"), ("order_witness", "S-12"), ("payload_source", "S-12")]
FRAG = dict(accesses="S-12", activation="S-12", affordable="S-7", after="S-18", arity="S-7", binary_digits="S-12", bindings="S-12", cause="S-18", construction="S-12", debit="S-3", deficit="S-10", definition="S-12", header="S-13",
    in_range="S-12", index="S-12", natural="S-12", outstanding="S-18", pair="S-3", phase="S-3", publication="S-3", reference="S-12", replaces="S-10", requested="S-7", size_pass="S-10", slots="S-12", tuple="S-12", unreserved="S-3", width="S-12")
NAMED = dict(prepayment="PI:132", ready_arguments="PI:132", origin="PI:132", paid_event="PI:132", argument_origin="PI:128", argument_paid_event="PI:128", subject_origin="R3:19", contribution_reads="E2:120", operand_headers="E2:114", wrong_kind_add_price="E2:114",
    wrong_kind_sub_price="E2:114", result_source="E2:63", route="E2:114", interned="PI:143", construction_affordable="E3:118", work_affordable="E3:118", bound_at_prefix="PI:145", selection="PI:147", contributions="E2:114", alpha="E2:114", gamma="E2:114",
    pending_arguments="E2:120", pending_construction="R3:20", pending_primitives="E2:120", requested="E3:124", attempted_debit="E3:124", debit_attempted="E3:124", request_prefix="E3:124", fragments="E3:124", event_debit="E3:124", terminal="E3:122", commit="E3:122", kind="PI:75", observer="E3:79", start_context="PI:24")
STOP = ("after", "cause", "scheduled_stage", "committed_prefix", "committed_pair", "outstanding_at_stop")
def settle(kind, path):
    segs = path.replace("[]", "").split("."); last = segs[-1]
    if kind == "pre-entry": return "page", "E3:79-107"
    if "start_context" in segs[:-1]: return "page", "E3:116,120,126 PI:24"
    if path in ("batch", "start"): return "page", "PI:24"
    if kind == "public-projection":
        if segs[0] == "private_projection_accesses" and len(segs) > 1: return ("page", "E3:116") if last == "failure_argument" else ("unsaid", "S-17")
        return ("name", "E3:116 S-17") if last == "result" or last == "arguments" else ("page", "E3:116 PI:87")
    home = "S-9" if kind != "private-event" else "S-1"
    if kind == "private-event":
        if segs[0] == "terminal" and segs[-1] != "terminal" and segs[1] == "stop": return ("page", "E3:122,124") if last in STOP or last == "stop" else ("unsaid", "S-7") if last in ("axis", "limiting_scope") else ("name", "E3:122,124 S-7")
        if segs[0] == "terminal": home = "S-4"
        if segs[0].startswith("pending"): home = "S-6" if last == "pending_loops" else "S-5"
        if segs[0] == "primitive": home = "S-8"
        if segs[0] == "source": home = "S-11"
        if segs[0] == "activation": home = "S-2"
        if segs[0] == "fragments": home = "S-3" if len(segs) == 1 else FRAG.get(segs[2] if segs[1] == "publication" and len(segs) > 2 else segs[1], "S-7")
        if path in ("balances_before", "settled", "deficits", "requested", "attempted_debit", "debit_attempted", "event_debit", "committed_pair", "committed_prefix_after", "committed_prefix_before", "latest_debit", "phase", "outstanding") or segs[0].startswith("holds"): home = "S-3"
    else:
        if kind.endswith("rule-selection") and segs[0] in ("ready_arguments", "rejected", "selected", "failure", "selection", "call_commit_ordinal", "callee_activation", "phase", "target"): home = "S-15" if len(segs) > 1 and segs[0] in ("rejected", "selected") else "S-14"
        if kind.endswith("analysis-select") and segs[0] in ("accesses", "selection", "subject_header", "subject_origin", "subject_reference"): home = "S-16"
        if kind.endswith("let-extension") and segs[0] not in ("kind", "observer", "transition", "available", "committed_prefix"): home = "S-11"
        if segs[0] == "stop": return ("page", "E3:122,124") if last in STOP else ("name", "PI:145 S-9")
    if len(segs) > 1 and segs[-2] in ("paid_event", "origin", "commit", "site", "let_site", "subject_site", "analysis_site", "body", "subject_origin", "argument_paid_event", "argument_origin", "initializer_paid_event", "initializer_origin"): home = "S-4"
    if len(segs) > 1 and segs[-2] in ("header", "subject_header"): home = "S-13"
    for k, v in UNDER:
        if k in segs: home = v
    return ("name", NAMED[last] + " " + home) if last in NAMED and not (last == "kind" and len(segs) > 1) else ("unsaid", home)
if __name__ == "__main__":
    rows = [l.split("\t") for l in open(sys.argv[1], encoding="utf-8").read().splitlines()]; tally = collections.Counter(); by = collections.Counter()
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write("kind\tpath\tstatus\tsettled by\tcount\tsorts\tabsence\tvalues seen\tevents\ta start\n")
        for r in rows: s, w = settle(r[0], r[1]); tally[r[0].split("/")[0], s] += 1; by[w.split()[-1] if s != "page" else "page"] += 1; f.write("\t".join([r[0], r[1], s, w, *r[2:]]) + "\n")
    print(len(rows), "paths"); [print(*k, v) for k, v in sorted(tally.items())]; print({s: sum(v for k, v in tally.items() if k[1] == s) for s in ("page", "name", "unsaid")}); print(dict(sorted(by.items(), key=lambda x: (len(x[0]), x[0]))))
