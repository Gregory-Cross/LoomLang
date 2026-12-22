#!/usr/bin/env python3
"""Compare separately frozen author evidence to the independent finite audit."""
from collections import Counter
from pathlib import Path
import hashlib
import json

from blind_guard_model import Machine, STARTS

AUTHOR = Path(__file__).resolve().parent.parent
docs = {d["start"]: d for d in json.loads(STARTS.read_text())}
frozen = {name: digest for line in (AUTHOR / "FREEZE-V1.sha256").read_text().splitlines()
          for digest, name in (line.split(),)}
name = "B15-PREDICTIONS-V1.json"
raw = (AUTHOR / name).read_bytes()
assert hashlib.sha256(raw).hexdigest() == frozen[name]
outputs = json.loads(raw)
counts = Counter()
seen = set()

def render(author):
    if isinstance(author, int):
        return author
    assert isinstance(author, list), author
    if author[0] == "tuple":
        return [render(x) for x in author[1]]
    assert author[0] == "case", author
    return {"choice": author[1], "number": author[2], "payload": render(author[3])}

def eq(got, expected, desc):
    assert got == expected, (card, observer, desc, got, expected)
    counts[desc] += 1

for au in outputs:
    card, observer = au["start"], au["observer"]
    assert (card, observer) not in seen
    seen.add((card, observer))
    inp = docs[card]
    ob = "ordinary" if observer == "ordinary" else "linked"
    own = Machine(inp, ob).run(True)
    au_class, pub, pr = au["class"], au["public"], au["private"]
    outcome = own["outcome"]
    expected_class = {"returned":"return","pre-entry":"pre-entry",
                      "work-stop":"stop","result-allowance-stop":"stop"}.get(outcome, "failure")
    eq(au_class, expected_class, "outcome")
    if outcome == "pre-entry":
        eq((pr, set(pub)), (None, {"report"}), "pre-entry-no-purchase")
        r = pub["report"]
        eq((r["subject"], r["phase"]), (inp["context"]["program"],"pre-entry"), "pre-entry-identity")
        if own["tag"] == "missing-test":
            eq((r["cause"], tuple(r["locus"])), ("missing-membership-test", ("call", *own["target"].split("."), own["position"])), "pre-entry-locus")
        elif own["tag"] == "unadmitted-handle":
            eq((r["cause"], tuple(r["locus"])), ("unadmitted-handle", ("admission-map", inp["context"]["admission_map"], own["target"])), "pre-entry-locus")
        else:
            eq((r["cause"], tuple(r["locus"])), ("missing-c-grant", ("export", inp["context"]["export"])), "pre-entry-locus")
        continue
    if outcome == "returned":
        eq([render(pub["result"])], own["rendered"], "return-payload")
    elif expected_class == "failure":
        af = pub["failure"]
        kind = {"guard-rejection":"guard", "unmatched":"unmatched", "result-rejection":"result"}[outcome]
        eq((af["kind"], af["definition"], af["held"]), (kind, own["target"], own["held"]), "failure-kind-target-held")
        eq(list(map(render,af["args"])), own["rendered"], "failure-ordered-payload")
        if kind == "guard":
            role, i = own["tag"][:-1].split("(")
            eq(af["check"], [role, int(i)], "guard-role-number")
        else:
            eq(af.get("check"), own.get("tag"), "other-failure-check")
    else:
        eq(pub["stop"], "work" if outcome == "work-stop" else "result-check-allowance", "stop-axis")
        if outcome == "work-stop":
            d, n = own["stop_site"].split(".",1)
            eq((pr["terminal"]["key"], pr["terminal"]["activation"], pr["terminal"]["phase"]),
               ([d,n,own["stop_visit"]],own["stop_activation"],"WorkCheck"),"first-stop-key")
    if ob == "linked":
        b = pub["selected"]
        eq([b["debit"], b["available"]], own["purchase"], "exact-purchase")
    else:
        eq("selected" in pub, False, "ordinary-no-exact-fields")
    eq((pr["pair"],len(pr["paid"])), (own["remaining"],own["commits"]), "final-pair-paid")
    own_paid = []
    for b in own["events"]:
        if "commit" not in b:
            continue
        d,n = b["site"].split(".",1)
        own_paid.append({"key":[d,n,b["visit"]],"index":b["commit"],
                         "activation":b["activation"],"debit":b["debit"]})
    eq(pr["paid"], own_paid, "paid-ledger")
    eq(len(pr["events"]),len(own["events"]),"event-count")
    for a, b in zip(pr["events"],own["events"]):
        d, n = b["site"].split(".",1)
        eq(a["key"],[d,n,b["visit"]],"event-key")
        eq((a["activation"],a["before"],a["request"],a["prefix"],a["terminal"],a["after"]),
           (b["activation"],b["before"],b["request"],b["prefix"],b["phase"],b["available"]),"event-balance-and-phase")
        expected_kind = {"written-call":"call","T1":"test"}.get(b["kind"],b["kind"])
        eq(a["kind"], expected_kind,"event-kind")
        if b["phase"] == "Commit":
            eq((a["phases"],a["debit"],a["hold"],a["ordinal"]),
               (["Quote","WorkCheck","Hold","Stage","Commit"],b["debit"],b["hold"],b["commit"]),
               "event-commit-record")
        else:
            eq((a["phases"],a["deficit"],a["hold"],"stage" in a,"debit" in a),
               (["Quote","WorkCheck"],b["deficits"],[0,0],False,False),"unpaid-event-has-no-stage-or-debit")
        if expected_kind == "test":
            q = a["quote"]
            eq((q["name"],[r["ref"] for r in q["reused"]],[r["witness"] for r in q["reused"]]),
               (b["target"],b["ready_reused_refs"],b["reused_origins"]),"test-order-and-reused-origins")
            if b["phase"] == "Commit":
                eq(a["stage"]["bindings"],b["ready_reused_refs"],"test-bound-ready-refs")
        if expected_kind == "call":
            q = a["quote"]
            eq((q["target"],[r["ref"] for r in q["args"]],[r["witness"] for r in q["args"]],q["witness"]),
               (b["target"],b["refs"],b["assigned"],b["assigned"]),"written-witness-assignment")
        if expected_kind in ("local","literal","entry") and b["phase"] == "Commit":
            eq(a["stage"]["ref"],b["ref"],"leaf-stage-reference")

    ar = [r for r in pr["structure"] if r["type"]=="ready"]
    br = [r for r in own["structural"] if r["step"]=="ready"]
    eq(len(ar),len(br),"ready-count")
    for a,b in zip(ar,br):
        d,n = b["site"].split(".",1)
        eq((a["key"],a["activation"],a["target"],[r["ref"] for r in a["args"]],[r["witness"] for r in a["args"]]),
           ([d,n,b["call_visit"]],b["activation"],b["target"],b["refs"],b["origins"]),"ready-order-origins")
    ar = [r for r in pr["structure"] if r["type"] in ("match","unmatched")]
    br = [r for r in own["structural"] if r["step"] in ("select-rule","nonmatch")]
    eq(len(ar),len(br),"matcher-count")
    for a,b in zip(ar,br):
        eq((a["definition"],a.get("rule"),[(x["rule"],x["position"]) for x in a["rejected"]]),
           (b["target"],b.get("chosen"),[(x["rule"],x["first_bad_position"]) for x in b["rejected"]]),
           "first-match-and-prior-rejections")
        if "substitution" in b:
            eq({k:r["ref"] for k,r in a["substitution"].items()},
               {k.rsplit(".",1)[-1]:v for k,v in b["substitution"].items()},"chosen-rule-substitution")
    ar = [r for r in pr["structure"] if r["type"]=="test-settlement"]
    states = ("accept","reject","unpaid-test","body-cut","propagated-test-unmatched")
    br = [r for r in own["structural"] if r["step"] in states]
    eq(len(ar),len(br),"test-settlement-count")
    for a,b in zip(ar,br):
        state = "test-failure" if b["step"]=="propagated-test-unmatched" else b["step"]
        role,i = b["tag"][:-1].split("(")
        eq((a["name"],a["role"],a["state"]), (b["test"],[role,int(i)],state),"test-first-settlement")
        if state in ("accept","reject"):
            eq(a["returned"]["ref"],b["ref"],"test-truth-reference")
    ar = [r for r in pr["structure"] if r["type"]=="result-check"]
    br = [r for r in own["structural"] if r["step"]=="result-check"]
    eq(len(ar),len(br),"result-map-count")
    for a,b in zip(ar,br):
        d,n = b["checking_call"].split(".",1)
        eq((a["key"],a["definition"],a["map"],a["obtained"]["ref"],a["obtained"]["witness"],
            a["disposition"],a["pair"]),
           ([d,n,b["call_visit"]],b["target"],b["map"],b["ref"],b["producer"],b["settlement"],b["available"]),
           "reached-result-map-record")

assert seen == {(d,o) for d in docs for o in ("ordinary","linked-exact")}
print(f"PASS: {len(seen)} source-blind comparisons to author freeze {frozen[name]}.")
for label,count in sorted(counts.items()):
    print(f"{label}\t{count}")
