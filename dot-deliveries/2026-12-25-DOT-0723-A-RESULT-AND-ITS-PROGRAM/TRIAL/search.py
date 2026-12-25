from itertools import product
from pathlib import Path
from hashlib import sha256
import json, sys, time
def search(k):
    count = 0
    for a in product(range(k), repeat=5):
        count += 1
        if all(a[i] != a[(i+1)%5] for i in range(5)):
            return {"found": list(a), "visited": count, "complete": False}
    return {"found": None, "visited": count, "complete": True}
start = time.perf_counter_ns()
results = {str(k): search(k) for k in (3,2)}
search_ns = time.perf_counter_ns() - start
record_start = time.perf_counter_ns()
source = Path(__file__).read_bytes()
record = {"problem":"C5 proper labelled colouring", "k":[3,2], "range":"0..k-1", "order":"lexicographic", "edges":[[0,1],[1,2],[2,3],[3,4],[4,0]], "source_sha256":sha256(source).hexdigest(), "python":sys.version.split()[0], "command":"python -B search.py", "results":results,"search_ns":search_ns}
with Path("record.json").open("x") as f:
    json.dump(record,f,indent=2); f.write("\n")
print(json.dumps({"search_ns":search_ns,"record_write_ns":time.perf_counter_ns()-record_start}))
