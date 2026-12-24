"""python -B test_checker.py [CHECKER.py] : holes/no-* must get a no, holes/yes-* a yes with the evaluator's record, for both observers. Needs no compiler.
Each no-* is a text that the first form of the checker took, and whose program prints another record, prints none, crashes or doesn't compile."""
import hashlib, importlib.util, json, sys
from pathlib import Path
getattr(sys, "set_int_max_str_digits", int)(0)
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("checker", sys.argv[1] if len(sys.argv) > 1 else HERE / "checker.py")
checker = importlib.util.module_from_spec(spec); spec.loader.exec_module(checker)
records = json.loads((HERE / "holes/records.json").read_text(encoding="utf-8")); seen = {"no": 0, "yes": 0}; bad = 0
for text in sorted((HERE / "holes").glob("*.c")):
    want, name = text.stem.split("-", 1); start = json.loads(text.with_suffix(".json").read_bytes())
    for observer in ("ordinary", "linked-exact"):
        ok, said = checker.examine(text.read_bytes(), start, observer); seen[want] += 1
        if ok != (want == "yes") or ok and hashlib.sha256(said).hexdigest() != records[name][observer]:
            bad += 1; print("FAILED", text.name, observer, "yes" if ok else said.decode())
print(seen, "FAILED %d" % bad if bad else "PASS")
if min(seen.values()) == 0 or len(records) * 2 != seen["yes"]: raise SystemExit("FAILED: cases are missing")
raise SystemExit(bool(bad))
