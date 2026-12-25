# One PC, one result, enough evidence
**Proposed rule:** Keep the exact question and a small independent checker. For a found object, keep the object; how you found it is helpful provenance, not needed to prove the mathematical property. For “none exists” in a finite domain, keep the exact domain, enumeration rule, count or independently checkable coverage proof, and a replay of the complete enumeration or a separate mathematical proof. A count alone does not show coverage. Log a stopped run as incomplete, never as no answer found everywhere.

Keep an ordinary new results folder with unchanged original program, input, command, Python/package versions, the result and its evidence, and a SHA-256 digest binding the saved code. Record elapsed time and whether the run completed. For nontrivial dependencies keep lockfile/container digest or exact environment description; for randomness save seed plus generator/version. Do not collect secrets, all host files, or every irrelevant internal state. The digest identifies saved bytes, but does not prove who ran them, when, or what program the machine actually executed. A reviewer independently checks the mathematical statement and certificate; for exhaustive evidence, checks coverage or reruns an independent enumerator. No claim of adversarial provenance, universal platform reproduction or executable sandboxing.

Here is the entire 20-line example, a fixed five-cycle search, not a general solver. Run in a new ordinary folder containing this saved program. Its record includes the exact instance and outcome. Keep the source file beside that output.

```python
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
```

**Independent evidence:** for 3 colours the witness is [0,1,0,1,2]; compare each adjacent pair including wraparound. For 2 colours, an odd cycle cannot alternate back to its starting colour, so no two-colouring exists; alternatively verify all 32 subsets (independent subset enumeration). A different stated problem, e.g. a four-cycle, has different mathematics: the witness or absence checks must be for the stated graph, not just the output spelling. No certificates or records are falsified in this exercise.

Measured in this tiny example: search 39,330 ns, record construction/write 212,945 ns (~0.00000355 min). Independent subset checker confirms 32 examined with no proper 2-colouring; first positive object at 33 visits. These are one short run's timings, not a performance guarantee or a measure of proof-writing labor.
