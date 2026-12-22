"""Two artificial seam controls, separate from writer-emission reach counts.

No physical send, resource injection, process, or compiler is started. The
inputs are two already frozen author result documents and the timing/ordering
rules in E3 EDITION:67,122,128, REFERENCE:15–16 and PI:212–222.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def preserved_case(want):
    rows=json.loads((ROOT/"BASELINE.json").read_bytes())
    idx=next(r for r in rows if r["name"]==want)
    b=(ROOT/idx["file"]).read_bytes()
    if hashlib.sha256(b).hexdigest()!=idx["sha256"]:
        raise AssertionError("frozen case changed")
    return json.loads(b)


def own_scope(reference, sink, early=False):
    """A tiny timing distinction, not a prediction of native storage keys."""
    owner=["initializer",reference]
    steps=["preflight","prepare","publication"]
    if early:
        steps.append("owner-move")
        owner[0]="let-binder"
    steps.append("send-ok" if sink else "send-failed")
    if sink and not early:
        steps.append("owner-move")
        owner[0]="let-binder"
    return {"steps":steps,"owner":owner,"next_record_allowed":sink,
            "outcome":"complete-model-control" if sink else "incomplete"}


def subject_identity(r):
    return tuple(r[k] for k in ("site","visit","activation"))


def classify_prefix(expected, received, output_failure, premature=False):
    """Strict prefix is incomplete only with independently supplied failure evidence."""
    e=next(x for x in expected if "stop" in x.get("terminal",{}))
    if premature and e in received:
        return "accepted-on-stop-only"
    if received==expected and not output_failure:
        return "complete-model-control"
    if output_failure and expected[:len(received)]==received:
        return "incomplete"
    return "reject-unsigned-prefix"


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    let=preserved_case("T05-let-local-origin")
    expected=let["run"]["records"]
    row=next(r for r in expected if r.get("event")=="let-extension")
    assert row["bound_at_prefix"]>=2
    success, prior, early = (own_scope(row["reference"],*opts) for opts in (
      (True,False),(False,False),(False,True)))
    assert success["owner"][0]=="let-binder"
    assert prior["owner"][0]=="initializer" and early["owner"][0]=="let-binder"
    assert not prior["next_record_allowed"] and prior["outcome"]==early["outcome"]=="incomplete"
    cut=preserved_case("V04-three-open-one-closed")
    rs=cut["run"]["records"]
    e=next(x for x in rs if "stop" in x.get("terminal",{}))
    after=rs[rs.index(e)+1:]
    assert [r["event"] for r in after]==["analysis-subject-cut"]*3
    full=[subject_identity(r) for r in after]
    active=[]
    for r in rs[:rs.index(e)]:
        if r.get("event")=="analysis-enter":
            active.append(subject_identity(r))
        elif r.get("event")=="analysis-select":
            assert active.pop()==subject_identity(r)
    assert full==active[::-1]
    prefix=rs[:-1]
    assert e in prefix and len(prefix)==len(rs)-1
    classes={
      "complete_no_failure":classify_prefix(rs,rs,False),
      "strict_prefix_no_failure_evidence":classify_prefix(rs,prefix,False),
      "same_prefix_with_independent_failure_evidence":classify_prefix(rs,prefix,True),
      "complete_bytes_but_failure_evidence":classify_prefix(rs,rs,True),
      "mutant_matching_stop_only":classify_prefix(rs,prefix,False,True),
    }
    assert list(classes.values())==[
        "complete-model-control","reject-unsigned-prefix","incomplete","incomplete","accepted-on-stop-only"]
    out={"scope":"ARTIFICIAL-SEAM-ONLY; no direct writer/native reach, wire, holder or transport claim",
         "E31":{"scaffold":let["name"],"reached_site":row["site"],"paid_prefix":row["bound_at_prefix"],
                "successful":success,"failure_correct":prior,"failure_mutant":early},
         "E61":{"scaffold":cut["name"],"unchanged_stop":e["terminal"]["stop"],"expected_cut_ids":full,
                "missing_final_cut":full[-1],"classes":classes}}
    b=(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode()
    path=ROOT/"SEAM-RESULTS.json"
    if args.check:
        assert path.read_bytes()==b
    else:
        path.write_bytes(b)
    print("2 independent artificial seam checks distinguish before-send owner mutation and incomplete cut prefix")


if __name__=="__main__":
    main()
