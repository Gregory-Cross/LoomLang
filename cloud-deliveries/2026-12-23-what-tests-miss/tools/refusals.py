"""Why is each refused document refused, and is each seen to fail?   python3 refusals.py STARTS.jsonl > ../results/refusals.tsv
The fault: where the evaluator tells a refusal, it ends with exit 0 and no word if the reason is the one that LOOM_FAULT gives, so just this rule of the reader is dead.
A reason is the evaluator's message without places, names and numbers. The last column says how many of the first 552 are refused for the same reason."""
import collections, json, os, re, sys
import lab
OLD = "  with Malformed m ->\n"
FAULT = OLD + '''    (match Sys.getenv_opt "LOOM_FAULT" with Some f when f = m -> exit 0 | _ -> ());\n'''
def reason(m):
    m = re.sub(r"^program: ", "", m).strip(); m = re.sub(r" ?\(?at (byte )?[/#]?\S*\)?$", "", m) if " at byte " not in m else m.split(" at byte ")[0]
    m = re.sub(r"/[\w./~-]+:? ?", "", m); m = re.sub(r'"[^"]*"', "N", m); return re.sub(r"\b\d+\b", "0", m)
def names(m, d):
    ns = {*d["pool"], *d["program"]["definitions"]} if isinstance(d.get("pool"), dict) and isinstance(d.get("program"), dict) and isinstance(d["program"].get("definitions"), dict) else set()
    for f in (d["program"]["definitions"].values() if ns else ()):
        if isinstance(f, dict) and isinstance(f.get("sites"), dict): ns |= set(f["sites"])
    return " ".join("N" if w.strip(":,.") in ns or re.fullmatch(r"[\w]+(\.[\w]+)+", w.strip(":,")) else w for w in m.split())


def main():
    ev, why = lab.build(lab.WORK / "refusals", [lab.replaced("program.ml", OLD, FAULT)])
    if not ev: sys.exit(why)
    def of(line):
        c, out, err = lab.run(ev, line, "ordinary"); return names(reason(err), json.loads(line)) if c == 2 else None, err
    old = collections.Counter(of(l)[0] for _, l, w in lab.the_set() if w["ordinary"][0] == 2); bad = 0
    print("document\tthe evaluator's reason\tit fails if this refusal isn't told\tof the first 552 refused for it")
    for l in open(sys.argv[1], "rb").read().split(b"\n")[:-1]:
        n = json.loads(l)["start"]; os.environ.pop("LOOM_FAULT", None); r, err = of(l + b"\n")
        if r is None: continue
        os.environ["LOOM_FAULT"] = re.sub(r"^program: ", "", err); f = lab.run(ev, l + b"\n", "ordinary")[0] != 2 and lab.run(ev, l + b"\n", "linked-exact")[0] != 2; bad += not f
        print(n, err[:160].replace("\t", " ").replace("\n", " "), "yes" if f else "NO", old[r], sep="\t")
    sys.exit(bad > 0)
if __name__ == "__main__": main()
