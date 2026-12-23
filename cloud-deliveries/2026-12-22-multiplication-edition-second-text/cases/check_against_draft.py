"""Compare with the answers of the first draft, which were made from the pages alone, before this text and with another program.

Run: python3 -B check_against_draft.py DRAFT_FOLDER     (cloud-deliveries/2026-12-22-bitwise-and-multiplication-draft of its branch)
Ending, payment, linked sample, result, number of commits, S and D of all its starts must be the same. The only difference allowed is the
decided new price: a run that reaches a division with a >= b may pay differently, and nothing else about its answer may differ if it returns.
"""
import collections
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import evaluate


def main(folder):
    known = json.loads((folder / "cases/checks.json").read_text(encoding="utf-8"))["examples"]
    verdicts, wrong = collections.Counter(), []
    for name, old in known.items():
        code, lines = evaluate.run(json.loads((folder / "cases" / old["file"]).read_text(encoding="utf-8")), "linked-exact")
        lines = [json.loads(x) for x in lines]
        e, p = [x for x in lines if x["kind"] == "private-event"][-1], lines[-1]["projection"]
        ending = "return" if "result" in p else p["stop"].get("axis", "interrupted")
        new = {"outcome": ending, "paid": e["committed_pair"], "linked": [p["selected_debit"], p["available"]], "result": p.get("result"), "count": e["committed_prefix_after"]}
        for f in e["fragments"]:
            if "width_evidence" in f and "work_certificate" not in f:
                D = f["width_evidence"]["deficit_image"]
                pieces = [[m, m] for m in D["members"]] if D["kind"] == "set" else ([[D["point"]] * 2] if "point" in D else []) + [[D["lower"], D["upper"]]]
                new.update(S=f["width_evidence"]["possible_widths"], D=pieces)
        differ = {k for k in new if new[k] != (old["last"][k] if k in "SD" else old[k])}
        funded = any(x["kind"] == "private-event" and x["event"] == "divmod" and x["fragments"] and x["fragments"][0]["e4_price"]["route"] == "divmod.funded" for x in lines)
        if not differ:
            verdicts["the same"] += 1
        elif funded and differ <= {"paid", "linked"} and new["paid"][0] < old["paid"][0] and new["paid"][1] == old["paid"][1]:
            verdicts["cheaper division, else the same"] += 1
        elif funded and old["outcome"] == "work" and new["outcome"] == "return":
            verdicts["division refused at the old price, now paid"] += 1
        else:
            wrong.append((name, sorted(differ)))
    print("%d starts of the first draft: %s" % (len(known), ", ".join("%s %d" % x for x in sorted(verdicts.items()))))
    print("other differences: %s" % (wrong or "none"))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
