"""The comparer's own cases in a1_rules.py, a1_analysis.py and a1_case.py, on the evaluator's records in place of an image's (their own way there ends at the pinned assembler).
TREE=.. EV=.. python3 -B order.py"""
import json, sys, types
import feed
sys.modules.setdefault("launcher", types.ModuleType("launcher")); sys.modules["launcher"].LIMIT = 1 << 27
import a1_analysis, a1_case, a1_rules
total = bad = 0


def judge(what, rows):
    global total, bad
    rows = list(rows); wrong = [r for r in rows if r["differ"]]
    total += len(rows); bad += len(wrong)
    print(f"{what}: {len(rows)} cases, {len(wrong)} not as expected", wrong[:2])


text = lambda start, o="ordinary": feed.evaluated(feed.a1_emit.written(start), o)[1].decode()
names = ("jump-rule", "cut-jump-rule-W5", "cut-open-two-subjects-W4", "same-names", "deep-63-2", "cut-origin-both-W3")
judge("a1_rules.order", a1_rules.order({n: text(a1_rules.STARTS[n]) for n in names}))
rows = [(n, s) for replay in (False, True) for n, s, _ in a1_analysis.rows(a1_analysis.TABLE, replay)]
own = {n: s for n, s, _ in a1_analysis.rows(a1_analysis.TABLE, False)}
judge("a1_analysis.comparers", a1_analysis.comparers({(n, "development", o): t for n, s in own.items() if len(feed.a1_emit.written(s)) < 20000 for o in feed.OBSERVERS for t in [text(s, o)] if t}))
mine = {n: s for n, s, _ in a1_case.rows()}
start = mine["one-payload-all-tags"]
judge("a1_case.named", a1_case.named({("one-payload-all-tags", "ordinary"): text(start)}, start))
judge("a1_case.comparers", a1_case.comparers(text(mine["let-in-body"]), mine["let-in-body"]))
print("cases", total, "not as expected", bad); sys.exit(bool(bad))
