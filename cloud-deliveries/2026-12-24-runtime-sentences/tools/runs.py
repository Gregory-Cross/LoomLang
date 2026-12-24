import sys, random, collections, time, pickle
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from base import *; from model import *; from watch import *; import walks

MODE, IMAGES, RUNS, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
CHOICES = ["option", "order", "truth"]
def value(pool, l):
    e = pool[l]
    if type(e) is int: return nat(e)
    if e[0] == "natural": return nat(int(e[2][::-1], 2))
    return ("t", *(value(pool, x) for x in e[1])) if e[0] == "tuple" else ("c", CHOICES.index(e[1]), e[3], value(pool, e[4]))
def work(seed):
    R = random.Random(seed); b = Bench(TREE, WORK / ("m1-" + MODE + str(seed) + os.environ.get("TAG", "")), MODE, json.loads(os.environ.get("EDITS", "[]")))
    sites, root, labels = walks.program(R, R.choice([0, 1, 2, 2, 3, 4, 6]))
    extra = dict(e=["tuple", []], w=7)
    blank = walks.document(sites, root, {**extra, **{l: 0 for l in labels}}, 1)
    text = b.units(blank)["program.c"].decode(); rows = table(text); image = b.image(blank); subject = re.search(r'image program=\{"(\w+)"', text)[1]
    tally, wrong = collections.Counter(), []
    for n in range(RUNS):
        pool = dict(extra)
        for l in [*labels, "input"]: # an offer has each content once
            while True:
                pool[l] = walks.stored(R)
                if sum(value(pool, k) == value(pool, l) for k in pool) == 1: break
        offer = dict(frame=len(rows), input=value(pool, "input"), pool={l: value(pool, l) for l in pool})
        spoil = R.random() < .3
        offer, script = walks.edges(R, rows, offer, spoil)
        plan = offer["schedule"]
        d = walks.document(sites, root, {k: v for k, v in pool.items() if k != "input"}, pool["input"], *offer["grant"], plan or "no-external-interruption")
        script.append(("end", R.choice([0, 0, 0, 1, 2])))
        code, out, err, live, states = b.run(image, d, script, subject=subject)
        if len(states) != len(script): wrong.append(("(no state)", script, code, err, len(states), d["grant"], d["context"]["schedule"], d["pool"])); continue
        last, view = judge(rows, offer, CHOICES, script[:-1], out, states, True, tally, wrong, spoil)
        stopped = script[-1][1]
        if not last.fault:
            zero = stopped == 0 and not last.limit
            tally["r_exit", "exit %d" % code] += 1
            if (code == 0) != zero: wrong.append(("r_exit", script, code, err, stopped, last.limit))
            if live.get("blocks_allocated") != live.get("blocks_freed") or live.get("evidence") != "ok" or live["final_acquired"] != live["final_released"]: wrong.append(("(account)", script, live))
    return tally, wrong
if __name__ == "__main__":
    t = time.time(); total, bad = collections.Counter(), []
    with ProcessPoolExecutor(4) as e:
        for a, w in e.map(work, range(SEED, SEED + IMAGES)): total += a; bad += w
    for k, v in sorted(total.items()): print("%-20s %-44s %d" % (*k, v))
    print("calls compared:", sum(v for k, v in total.items() if k[0][0] != "("), "differences:", len(bad), "seconds: %.0f" % (time.time() - t))
    for k, v in collections.Counter(x[0] for x in bad).items(): print("  ", k, v)
    for x in sorted(bad, key=lambda x: len(x[1]))[:6]: print("   ", str(x)[:900])
