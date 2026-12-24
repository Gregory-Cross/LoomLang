"""Plays the author's own cases (the players of the author's test_run_sheet.py) to the short tool and compares the endings with what the author expects.
usage: python3 author_tests.py FOLDER-OF-THE-DELIVERY FOLDER-WITH-run_sheet.py"""
import json, pathlib, re, sys, tempfile
P = pathlib.Path; src = (P(sys.argv[1]) / "test_run_sheet.py").read_text(encoding="utf-8")
g = {}; exec(src[src.index("CHILD='''"):src.index("results=[]")], g)          # the player and its start, nothing else of the file
sys.path.insert(0, sys.argv[2]); import run_sheet as r
want = dict(re.findall(r"\('([\w-]+)','([\w-]+)'\)", src)); want.update({"stop": "stop", "scheduled-no-stage": "incomplete", "timeout": "incomplete", "signal": "incomplete", "descendant": "incomplete"})
word = {"incomplete": "unfinished", "document-refusal": "refused", "pre-entry": "refused"}
r.LEAD[:] = [sys.executable, "-B"]; r.SECONDS = 1; same = 0
with tempfile.TemporaryDirectory() as t:
    t = P(t)
    for mode, w in want.items():
        d = g["doc"]()
        if mode == "stop": d["context"]["schedule"] = {"selection": ["d", "r", 1], "after": "hold", "cause": "owner-stop"}
        if mode == "scheduled-no-stage": d["context"]["schedule"] = {"selection": ["d", "r", 1], "after": "commit", "cause": "owner-stop"}
        start = t / "s.json"; start.write_bytes((json.dumps(d, sort_keys=True, separators=(",", ":")) + "\n").encode()); player = t / "p.py"
        player.write_text(g["CHILD"].replace("mode=sys.argv[1]", f"mode={mode!r}"), encoding="utf-8")   # argv[2] is the observer in both forms
        s, why, _ = r.run(start, t / mode, player); w = word.get(w, "finished"); same += s["ended"] == w
        if s["ended"] != w: print(f"{mode}: the author wants {w}, the short tool says {s['ended']} ({why[:90]})")
print(same, "of", len(want), "the same")
