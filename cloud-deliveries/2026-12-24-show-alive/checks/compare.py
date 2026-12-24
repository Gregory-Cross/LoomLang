"""The tool against dot's models alive.py and count.py (dot/0563) and model.py (dot/0624), event by event.

usage: python3 compare.py TOOL MODELS0563 MODEL0624 EVALUATOR WHAT...     WHAT: files with a list of rows, or FOLDER of *.start.json + *.stdout.jsonl, or sets:E4TESTS, or e3:E3TESTS, or start:FILE
For each start the evaluator writes the record under a4-pair without L; the models run the same start without a limit.
Compared: values, calls + waiting names, growth at each event that has a check; and the peak. model.py has no events, only a peak."""
import copy, glob, gzip, importlib.util, json, lzma, os, subprocess, sys, tempfile
sys.setrecursionlimit(100000); sys.dont_write_bytecode = True
def load(name, path): s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m
TOOL, M1, M2, EV = sys.argv[1:5]
tool = load("mytool", TOOL); m1 = load("alive", M1 + "/alive.py"); m2 = load("count", M1 + "/count.py"); m3 = load("model", M2 + "/model.py")
def record(doc):
    data = json.dumps(doc, ensure_ascii=False).encode()
    p = subprocess.run([EV, doc["batch"] + "/" + doc["start"], "ordinary", "program-stdin", str(len(data))], input=data, capture_output=True)
    return p.stdout.decode() if p.returncode == 0 else None
def rows_of(doc, text):
    def it():
        for n, l in enumerate(text.split("\n")[:-1], 1): x = json.loads(l); x["#"] = n; yield x
    w = tool.Walk(doc, it()).run(); return [r for r in w.rows if r[6] and r[3]], w
def both(doc, text):
    """(differences, peak)"""
    rows, w = rows_of(doc, text); mine = [(r[0], r[1] + r[2], r[3]) for r in rows]; peak = max((sum(r) for r in mine), default=0); out = []
    d = copy.deepcopy(doc); d["grant"].pop("L", None)
    a = m1.Run(d).run(); one = [(e["values"], e["calls"], e["growth"]) for e in a.events if e["check"]]
    if one != mine or a.largest != peak: k = next((i for i, (x, y) in enumerate(zip(one, mine)) if x != y), min(len(one), len(mine))); out.append(f"alive.py: peak {a.largest} for {peak}, first at check {k + 1}: {one[k:k+1]} for {mine[k:k+1]}")
    d["grant"]["L"] = 10 ** 15
    c = m2.Count(d).run(); two = [(v, k, g) for v, k, g, ok in c.checks]
    if two != mine or c.peak != peak: k = next((i for i, (x, y) in enumerate(zip(two, mine)) if x != y), min(len(two), len(mine))); out.append(f"count.py: peak {c.peak} for {peak}, first at check {k + 1}: {two[k:k+1]} for {mine[k:k+1]}")
    if w.ending == "result":
        try: z = m3.Model(d).run()
        except m3.Unsupported as e: z = None; out.append("model.py of 0624: not modelled: " + str(e))
        except KeyError as e: z = None; out.append("model.py of 0624: breaks off: KeyError " + str(e))
        if z and z["peak"] != peak: out.append(f"model.py of 0624: peak {z['peak']} for {peak}")
    return out, peak, w
def fit(doc):
    d = copy.deepcopy(doc); d["grant"].pop("L", None)
    if d["context"]["descriptors"]["profile"] == "a4-live": d["context"]["descriptors"]["profile"] = "a4-pair"
    d["selection"] = [*next((n, s) for n, q in d["program"]["definitions"].items() for s, r in q["sites"].items() if r[0] not in ("let", "case_of")), 1]
    return d
if __name__ == "__main__":
    total = 0; bad = 0
    for what in sys.argv[5:]:
        items = []
        if what.startswith("sets:"):
            st = {}
            for l in open(what[5:] + "/starts.jsonl", "rb"):
                try: x = json.loads(l); st[x["start"]] = x
                except ValueError: pass
            for l in lzma.open(what[5:] + "/records.jsonl.xz", "rt", encoding="utf-8"):
                n, o, t = json.loads(l)
                if o == "ordinary" and t and '"kind":"pre-entry"' not in t: items.append((n, st[n], t, None))
        elif what.startswith("e3:"):
            for l in gzip.open(what[3:] + "/records.jsonl.gz", "rt", encoding="utf-8"):
                n, o, t = json.loads(l)
                if o == "ordinary" and t and '"kind":"pre-entry"' not in t: items.append((n, json.load(open(what[3:] + "/documents/" + n + ".json", encoding="utf-8")), t, None))
        elif what.startswith("start:"): d = json.load(open(what[6:])); items.append((d["start"], d, record(d), None))
        elif os.path.isdir(what):
            for f in sorted(glob.glob(what + "/*.start.json")): items.append((os.path.basename(f)[:-11], json.load(open(f)), open(f.replace(".start.json", ".stdout.jsonl"), encoding="utf-8").read(), None))
        else:
            docs = json.load(open(what)); hands = json.load(open(what.replace("DOCS", "HAND"))) if "DOCS" in what else [r["hand"] for r in docs]
            for d, h in zip(docs, hands): d = fit(d.get("start") if type(d.get("start")) is dict else d); items.append((d["start"], d, record(d), h))
        n = diff = hand = 0; peaks = []
        for name, doc, text, h in items:
            n += 1
            if text is None: print(what, name, "NO RECORD"); diff += 1; continue
            try: out, peak, w = both(doc, text)
            except Exception as e: out, peak = [f"{type(e).__name__}: {e}"], None
            if h is not None:
                # the hand answers of a run that its own L stops are compared up to that stop
                req = [sum(r[:4]) for r in w.rows if r[6] and r[3]]; want = h["requests"]
                if h.get("end", "") == "live": req = req[:len(want)]
                if req != want: out.append(f"hand: {want} mine {req}")
                else:
                    # one less than the peak: the first step that is refused, and the greatest sum before it
                    top = max(want, default=0); k = want.index(top) if want else 0; less = max(want[:k], default=0); told = h.get("one_less_largest", h.get("below"))
                    if told is not None and told != less: out.append(f"one less: hand {told} mine {less}")
                    else: hand += 1
            if out: diff += 1; print(what.split("/")[-1] or what, name, *out[:4], sep=" | ")
            peaks.append(peak)
        print(f"{what.split('/')[-1]}: {n} runs, {diff} with a difference" + (f", hand answers met {hand}" if items and items[0][3] is not None else "")); total += n; bad += diff
    print("in all", total, "with a difference", bad)
