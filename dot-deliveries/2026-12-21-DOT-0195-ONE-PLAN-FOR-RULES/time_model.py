"""After-the-fact author timing, not native, freeze criterion, or a decision score."""
import collections
import gc
import statistics
import time
from plans import PLANS
from reference import evaluate
from starts import population

offers = tuple(population())
arms = {"linear": None, **PLANS}
runs = collections.defaultdict(list)
names = list(arms)
for round_id in range(8):
    # Round-robin over the four relative positions, twice.
    order = names[round_id % 4:] + names[:round_id % 4]
    for name in order:
        gc.collect()
        start = time.perf_counter_ns()
        reads = 0
        for o in offers:
            r = evaluate(o, "linked-exact", arms[name])
            reads += sum(len(m.get("accesses",())) for m in r["matcher"])
        elapsed = time.perf_counter_ns() - start
        runs[name].append(elapsed)
        print(round_id + 1, name, len(offers), reads, elapsed)
print("arm, median ns, min ns, max ns")
for name in names:
    t=runs[name]
    print(name, int(statistics.median(t)), min(t), max(t))
