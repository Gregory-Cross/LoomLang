"""python3 edges.py EVALUATOR TREE: single changes of one start that look like a renaming or an extension: let in with the same end and price, let in with another, or refused?"""
import copy, json, pathlib, subprocess, sys
EV, T = sys.argv[1], pathlib.Path(sys.argv[2]); base = json.loads((T / "docs/start/unmatched.json").read_bytes()); base["declarations"] = [["leaf", 1], ["shape", 3]]
base["pool"].update(zero=0, empty=["tuple", []], mine=["case", "shape", 3, 1, "five"], left=["case", "leaf", 1, 0, "empty"]); base["admissions"] = {"input": "mine"}
base["program"]["definitions"]["unpack"]["rules"] = [{"patterns": [["con", "shape", 1, [["var", "v"]]]], "body": "content"}, {"patterns": [["var", "other"]], "body": "nothing"}]; base["program"]["definitions"]["unpack"]["sites"]["nothing"] = ["literal", "zero"]
def run(d):
    raw = json.dumps(d).encode(); p = subprocess.run([EV, "mine/unmatched", "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True); rows = [json.loads(x) for x in p.stdout.splitlines()]
    if p.returncode: return "refused: " + p.stderr.decode().strip()[:90]
    if rows[-1]["kind"] == "pre-entry": return "refused before the run: " + str(rows[-1]["report"].get("cause"))
    end = rows[-1]["projection"]; return json.dumps(end["result"] if "result" in end else end, ensure_ascii=False)[:60] + " for " + str(next(r["committed_pair"] for r in reversed(rows) if "committed_pair" in r))
def words(d, old, new): return json.loads(json.dumps(d).replace(old, new))
def ch(f): d = copy.deepcopy(base); r = f(d); return r or d
D = lambda d: d["program"]["definitions"]
def add(name, body): return ch(lambda d: D(d).update({name: body}))
def front(d): p = d["program"]; p["definitions"] = {"zero": {"parameters": ["x"], "root": "a", "sites": {"a": ["local", "zero.x"]}}, **p["definitions"]}
rows = [("as it is", base), ("a choice renamed everywhere", ch(lambda d: words(d, '"shape"', '"form"'))),
    ("renamed in the program, not in the input", ch(lambda d: words(words(d, '["con", "shape"', '["con", "leaf"'), '1, [["var", "v"]]', '0, [["var", "v"]]'))),
    ("two choices made one", ch(lambda d: (d.update(words(d, '"leaf"', '"shape"')), None)[1])), ("a choice called order", ch(lambda d: words(d, '"shape"', '"order"'))),
    ("a choice with a blank in its name", ch(lambda d: words(d, '"shape"', '"my shape"'))), ("a choice with a dot", ch(lambda d: words(d, '"shape"', '"my.shape"'))), ("a choice with 300 letters", ch(lambda d: words(d, '"shape"', '"%s"' % ("s" * 300)))),
    ("a site called entry", ch(lambda d: words(d, '"ask"', '"entry"'))), ("a site called as its parameter", ch(lambda d: words(d, '"input": ["local", "main.x"]}', '"x": ["local", "main.x"]}').__class__(words(words(d, '"input": ["local"', '"x": ["local"'), '"unpack", ["input"]', '"unpack", ["x"]')))),
    ("the declarations in another order", ch(lambda d: d["declarations"].reverse())), ("the two rules exchanged", ch(lambda d: D(d)["unpack"]["rules"].reverse())),
    ("a definition in front", ch(front)), ("behind, calling itself without end", add("more", {"parameters": ["x"], "root": "a", "sites": {"a": ["call", "more", ["b"]], "b": ["local", "more.x"]}})),
    ("behind, calling what isn't there", add("more", {"parameters": ["x"], "root": "a", "sites": {"a": ["call", "gone", ["b"]], "b": ["local", "more.x"]}})),
    ("behind, with an operand that can't be a number", add("more", {"parameters": ["x"], "root": "a", "sites": {"a": ["prim", "add", ["b", "c"]], "b": ["literal", "empty"], "c": ["literal", "zero"]}})),
    ("behind, forming a value that the pool has", add("more", {"parameters": ["x"], "root": "a", "sites": {"a": ["case", "leaf", 0, "b"], "b": ["literal", "empty"]}})),
    ("behind, with a choice that isn't declared", add("more", {"parameters": ["x"], "root": "a", "sites": {"a": ["case", "new", 0, "b"], "b": ["local", "more.x"]}}))]
for name, d in rows: print("%-48s %s" % (name, run(d)))
