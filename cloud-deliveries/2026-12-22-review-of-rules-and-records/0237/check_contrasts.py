"""The 60 contrasts: is the author's value forced by the pages (my reading, with lines at 9485e68), and does the evaluator's record of the same start show it?
F forced. N the fact is forced, its number or word is the author's own. C only the author's desk model has it. usage: python3 -B check_contrasts.py [--spoil]
E = compiler/m2/editions/E3/EDITION.md, PI = reference/ocaml/PROGRAM-INPUT.md, AN = ANALYSIS.md, MA = MATCH.md, UN = UNMATCHED.md, CA = CALL.md, TU = TUPLE.md, LI = LINKED-EXACT.md"""
import collections, json, sys
from common import *
J = {
"A01":("F","E:67 AN:12"),"A02":("F","E:67 PI:143"),"A03":("F","E:67 PI:130"),"A04":("F","E:15 PI:14 AN:12"),"A05":("F","E:67 PI:143"),"A06":("F","E:29 E:39-40 E:46"),"A07":("F","AN:11-12 PI:143"),
"A08":("F","E:15 AN:18"),"A09":("F","E:29 E:67"),"A10":("F","E:40 E:116 LI:5"),"A11":("F","E:116 LI:5"),"A12":("F","E:67 AN:13"),"A13":("F","E:67 PI:143"),"A14":("F","E:67 PI:130"),"A15":("F","E:67 PI:143 AN:14"),
"A16":("N","E:67 AN:14 (the page's word is Q-CaseNone)"),"A17":("F","E:29 E:67"),"A18":("F","AN:17-19 E:47"),"A19":("F","E:51 E:27 AN:62"),"A20":("F","E:65 PI:132"),
"R01":("F","E:69 MA:3"),"R02":("F","E:69 MA:3"),"R03":("F","E:69 PI:147 MA:36"),"R04":("N","PI:147 MA:11 (nothing is read; the word 'variable' is the model's, the records have no such line)"),"R05":("F","E:26 MA:32"),
"R06":("F","E:69 PI:147"),"R07":("F","MA:13 E:69 PI:147"),"R08":("F","MA:13 MA:36"),"R09":("F","E:69 MA:13"),"R10":("F","E:69 MA:13"),"R11":("F","CA:11 MA:17"),"R12":("F","E:26 E:65 CA:29"),
"R13":("N","E:69 PI:147 (positions from one, depth from zero; the last of the five paths is a variable, which reads nothing)"),"R14":("F","MA:11"),"R15":("F","E:69 PI:49"),"R16":("F","E:69 PI:49 MA:11"),
"R17":("F","E:69 UN:3 UN:7"),"R18":("F","E:26 E:42 UN:5"),"R19":("F","E:69 UN:19"),"R20":("F","E:69 PI:147 MA:36"),
"T01":("C","E:71 forces which calls jump; no record says it (a1_jumps.py, first text: 'The records do not say what jumped')"),"T02":("C","E:71 forces 'kept', not the number 1; no record has a depth"),
"T03":("N","E:71 MA:19 force three fresh ones; the evaluator counts from main = 1, the model from main = 0"),"T04":("C","E:71 'Preserve the creator for return'; no record has a creator"),"T05":("F","E:71 (as bound_by_commit of the new binding)"),
"T06":("F","E:3 MA:19 PI:130"),"T07":("N","E:71, numbers as T03"),"T08":("F","E:67 E:71"),"T09":("F","E:71 CA:11"),"T10":("F","E:26 E:71 (a jump is a written call)"),"T11":("F","E:67"),
"T12":("F","E:69"),"T13":("F","E:38 E:40"),"T14":("F","E:38 PI:145 (as let-extension lines)"),"T15":("C","E:38 'discharge', E:71 'release nested binders' before the jump; no line shows it, and the model's exits come at another time"),
"T16":("C","E:71 'Ordinary calls increase depth'; as T02"),"T17":("F","E:47 E:71"),"T18":("F","E:71 UN:7"),"T19":("F","E:65 CA:29"),"T20":("F","E:71 CA:11 E:47")}
def facts(doc):
    code, rows, err, _ = run(EXE, doc); val = values(doc, rows); V = lambda r: val[json.dumps(r)]; m = {}
    p = rows[-1]["projection"]; ev = [r for r in rows if r["kind"] == "private-event"]; st = [r for r in rows if r["kind"] == "private-structure"]
    paid = [r for r in ev if "commit" in r["terminal"]]
    m["result"] = p.get("result"); m["selected_debit"] = p["selected_debit"]; m["available"] = p["available"]; m["stop_axis"] = p.get("stop", {}).get("axis"); m["failure_args"] = p.get("failure", {}).get("payload", {}).get("arguments")
    m["paid"] = len(paid); m["tuple_count"] = sum(r["event"] == "tuple" for r in ev); m["main_sites"] = [r["occurrence"] for r in ev if r["definition"] == "main"]; m["local_binders"] = [r["source"]["binder"] for r in ev if r["event"] == "local"]
    sel = [r for r in st if r["transition"] == "analysis-select"]
    for k, r in enumerate(sel):
        z = r["selection"]
        for f, x in (("ordinal", r["subject_header"].get("alternative")), ("position", z.get("position")), ("binder", z.get("binding", {}).get("binder")), ("route", {"branch": "arm", "Q-CaseNone": "outside"}.get(z["kind"], z["kind"])), ("payload_reads", sum(a["access"] == "payload-reference" for a in r["accesses"])), ("prefix", r["committed_prefix"])): m[f"selection.{k}.{f}"] = x
    m["selection_routes"] = [m[f"selection.{k}.route"] for k in range(len(sel))]; m["selection_ordinals"] = [m[f"selection.{k}.ordinal"] for k in range(len(sel))]
    calls = [r for r in ev if r["event"] == "call"]
    for k, r in enumerate(calls):
        pre = r["fragments"][0]["prepayment"]; m[f"call.{k}.quote"] = r["requested"]; m[f"call.{k}.arguments"] = [V(q["reference"]) for q in pre]; m[f"call.{k}.witnesses"] = m["last_call_witnesses"] = [q["paid_event"]["commit_ordinal"] for q in pre]
    ru = [r for r in st if r["transition"] == "rule-selection"]; m["unreached_matchers"] = sum(r["selection"] == "unreached" for r in ru); ru = [r for r in ru if r["selection"] != "unreached"]
    m["matcher_selected"] = [r.get("selected", {}).get("rule") for r in ru]
    for k, r in enumerate(ru):
        tries = r["rejected"] + ([r["selected"]] if "selected" in r else []); q = f"matcher.{k}."
        m[q + "selected"] = r.get("selected", {}).get("rule"); m[q + "prefix"] = r["committed_prefix"]; m[q + "attempt_count"] = len(tries); m[q + "fail_positions"] = [t.get("failing_position") for t in tries]
        m[q + "discarded"] = [b["binder"].split(".")[-1] for t in tries for b in t.get("discarded_bindings", [])]
        hd = [[a["parameter_position"]] + [0] * a["payload_depth"] for t in tries for a in t["accesses"] if a["access"] == "pattern-header"]; m[q + "paths"] = hd; m[q + "probe_kinds"] = ["tag"] * len(hd)
    stage = [next(f for f in r["fragments"] if f["phase"] == "Stage") for r in calls if "commit" in r["terminal"]]
    m["transfer_acts"] = [f["activation"] - 1 for f in stage]; m["transfer_incoming"] = [f["bindings"][0]["bound_by_commit"] for f in stage]
    subj = [r for r in ev if (r["definition"], r["occurrence"]) == ("f", "s1")]; m["f_subject_visits"] = [r["visit"] for r in subj]; m["f_subject_acts"] = [r["activation"] - 1 for r in subj]
    m["lexical.let_enters"] = sum(r["transition"] == "let-extension" for r in st)
    return m
R = json.load(open(AUTHOR / "CONTRAST-RESULTS.json")); docs = {s["contrast_case"]: s["document"] for s in json.load(open(AUTHOR / "PAPER-STARTS.json"))}
if "--spoil" in sys.argv: R[2]["correct"] = 0
got = {k: facts(d) for k, d in docs.items()}; n = collections.Counter(); wrong = 0
print("contrast | class | pages | author's value | evaluator's record")
for c in R:
    cls, pages = J[c["id"]]; have = got[c["key"]].get(c["fact"], "no line"); v = c["correct"]; w = v
    if c["fact"] in ("result",) and not isinstance(v, int): w = text(v)
    if c["fact"] == "failure_args": w = [printed(x) for x in v]
    if c["id"] == "R13": w = v[:4]          # without the variable's path
    if c["id"] == "R04": w = []             # nothing is read
    ok = "same" if have == w else "no line" if have == "no line" else f"DIFFERS {have}"
    alt = "" if c["alternative"] != v else " ALTERNATIVE EQUAL"
    n[cls] += 1; n["record: " + ok.split()[0]] += 1; n["view " + c["view"]] += 1; wrong += ok.startswith("DIFFERS") or bool(alt)
    print(f"{c['id']} | {cls} | {pages} | {c['fact']} = {json.dumps(v, ensure_ascii=False)} | {ok}{alt}")
print(dict(n)); sys.exit(bool(wrong))
