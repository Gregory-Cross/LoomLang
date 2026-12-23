"""Own programs: compiled image against the evaluator, whole output, both observers, both builds; and the forms they reach.
python3 -B own_compare.py REPO TOOLS REF NEW_FOLDER FIRST LAST VARIANTS OWN-REACH.tsv [DUMP.jsonl]"""
import collections, concurrent.futures as cf, json, random, sys, time
from images import Side
from documents import evaluate, wire
import forms, own_programs as own
def events(ref, d):
    code, out, err = evaluate(ref, wire(d), "ordinary")
    if code: return None, err
    e = [r for r in map(json.loads, out.splitlines()) if r["kind"] == "private-event"]
    return [([r["definition"], r["occurrence"], r["visit"]], [r["committed_pair"][i] - r["event_debit"][i] for i in (0, 1)], r["requested"], r["committed_pair"]) for r in e if "commit" in r["terminal"]], out
def family(ref, seed, count):
    r = random.Random("variants-%s" % (seed if isinstance(seed, int) else seed[0]))
    if isinstance(seed, int): name = "own%d" % seed; d = own.Maker(seed).document(name)
    else: name, d = seed
    ev, _ = events(ref, d); docs = [d] + (list(own.variants(d, ev, r, count)) if ev else [])
    return name, docs
def main():
    repo, tools, ref, folder, first, last, count, out = sys.argv[1:9]; t = time.time(); side = Side(repo, tools, ref, folder)
    jobs = list(range(int(first), int(last))) + list(own.by_hand()); reach, programs, ends, bad, no_image = collections.Counter(), collections.Counter(), collections.Counter(), [], collections.Counter()
    dump = open(sys.argv[9], "w") if len(sys.argv) > 9 else None
    def one(job):
        name, docs = family(ref, job, int(count)); rows = []
        for mode in ("production", "development") if isinstance(job, tuple) or job % 5 == 0 else ("production",):
            try: image = side.build(name + mode, docs[0], mode)
            except ValueError as e: return name, docs, [("no image: %s" % e, evaluate(ref, wire(docs[0]), "ordinary")[0] == 2, None, "ordinary", set())]
            for d in docs:
                for o in ("ordinary", "linked-exact"):
                    sort, same, got, want = side.pair(image, d, o); rec = [json.loads(l) for l in want.splitlines()]
                    rows.append((sort, same, got, o, forms.forms(d, rec, o) if rec else set()))
                    if not same: bad.append((name, o, mode, sort, got, d))
            image.unlink()
        return name, docs, rows
    with cf.ThreadPoolExecutor(2) as pool:
        for name, docs, rows in pool.map(one, jobs):
            seen = set()
            for sort, same, got, o, f in rows:
                ends[sort, "equal" if same else "DIFFERENT"] += 1; reach.update(f); seen |= f
            programs.update(seen)
            if dump: dump.write("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in docs))
    for k, c in sorted(ends.items()): print("%6d" % c, *k, sep="  ")
    author = dict(l.split("\t")[:2] for l in open("REACH.tsv").read().splitlines()[1:]); never = [g for g in forms.ALL if author[g] == "0"]
    with open(out, "w") as f:
        f.write("form\truns of 0305\truns here\tprograms here\n")
        for g in forms.ALL: f.write("%s\t%s\t%d\t%d\n" % (g, author[g], reach[g], programs[g]))
    print("programs", len(jobs), "| forms never reached in 0305:", len(never), "of them reached here:", sum(reach[g] > 0 for g in never), "| still never:", "; ".join(g for g in forms.ALL if not reach[g]))
    print("different", len(bad), "seconds %.0f" % (time.time() - t))
    for b in bad[:3]: print(json.dumps(b, ensure_ascii=False)[:1500])
if __name__ == "__main__": main()
