"""Faults planted one at a time into the repaired files: does a test see each?   python3 -B mutate.py TREE COPY_FOLDER
Each line: the file, the fault, the tests that fail. Every test runs in a copy, never in TREE."""
import shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
TREE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
C, I = "development/stream_compare.py", "integration/"
F = [
 (C, "a stop after any commit is taken", 'and self.scheduled(item)):', '):'),
 (C, "the visit of the schedule isn't compared", '("definition", "occurrence", "visit")])', '("definition", "occurrence")] + [str(at["selection"][2])])'),
 (C, "the cause of the schedule isn't compared", ' and at["cause"] == stop["cause"]', ''),
 (C, "a failure is a result", 'not (self.stop or self.failed or self.reported)', 'not (self.stop or self.reported)'),
 (C, "a report is a result", 'not (self.stop or self.failed or self.reported)', 'not (self.stop or self.failed)'),
 (C, "a failure needs no search", ' or (ends == {"failure"}) != self.failed', ''),
 (C, "a head that fits always may fail", ' and call["start_context"]["meaning_manifest"]["head_coverage"][item["target"]] != "all-variable-head"', ''),
 (C, "a subject stays open after a failure", 'self.failed, self.open = True, []', 'self.failed = True'),
 (C, "a structure may follow a failure", 'if self.projected or self.stop or self.failed:', 'if self.projected or self.stop:'),
 (C, "an event may follow a failure", 'if self.failed or self.reported:\n', 'if self.reported:\n'),
 (C, "an event may follow a report", 'if self.failed or self.reported:\n', 'if self.failed:\n'),
 (C, "a4-pair has no analyses", 'ANALYSES = ("a3b-pair", "a4-pair")', 'ANALYSES = ("a3b-pair",)'),
 (C, "a division forms one value", 'DIVISIONS = ("a4-pair",)', 'DIVISIONS = ()'),
 (C, "every division forms three", 'parts = 2 if digits else 0', 'parts = 2'),
 (C, "divisions under E3 too", 'DIVISIONS = ("a4-pair",)', 'DIVISIONS = ("a3b-pair", "a4-pair")'),
 (C, "the pair costs 2", 'PAIR = 3 ', 'PAIR = 2 '),
 (C, "the digits aren't compared with the price", ' or sum(len(n["binary_digits"]) for n in made) != digits', ''),
 (C, "the roles aren't compared", '[n["role"] for n in made] != ["quotient", "remainder"][:parts] or ', ''),
 (C, "the slots aren't compared", 'one["slots"] != new[:2] if parts', 'False if parts'),
 (C, "the slots of a division by zero aren't compared", 'any(slot in new for slot in one["slots"])', 'False'),
 (I+"p2_resolve.py", "an operation missing", '"shl", "shr", "and", "or", "xor")', '"shl", "shr", "and", "or")'),
 (I+"p2_resolve.py", "the seven under E3 too", 'PRIMS = {"P2-2": ("add", "sub", "compare")}', 'PRIMS = {"P2-2": ("add", "sub", "compare", "mul", "divmod")}'),
 (I+"p2_resolve.py", "a4-pair as P2-2", '"a4-pair": "P2-3"}', '"a4-pair": "P2-2"}'),
 (I+"p2_verify.py", "no declarations in the record of E4", '*((data.declarations,) if resolution.version in LATER else ()),', '*((data.declarations,) if resolution.version == "P2-2" else ()),'),
 (I+"p2_receive.py", "E2's reader doesn't know the name", '"a3b-pair", "a4-pair"}', '"a3b-pair"}'),
 (I+"p2_receive_e3.py", "E3's reader doesn't know the name", 'PROFILES = ("a3a-pair", "a3b-pair", "a4-pair")', 'PROFILES = ("a3a-pair", "a3b-pair")'),
 (I+"p2_receive_e3.py", "an analysis may be an operand of the seven", 'if node[0] in (*BINARY, "get", "length"):', 'if node[0] in (*BINARY[:3], "get", "length"):'),
 (I+"p2_receive_e3.py", "a shared operand of the seven isn't waited for", 'any(node[0] in BINARY and node[1]', 'any(node[0] in BINARY[:3] and node[1]'),
 (I+"p2_gate.py", "a program that only reports goes at once", 'ONLY_MATCH = ("a4-pair",)', 'ONLY_MATCH = ()'),
 (I+"p2_gate.py", "the row's word alone is asked", 'not row.get("only_reports") and export != NO_RECORD', 'not row.get("only_reports")'),
 (I+"p2_gate.py", "the manifest's word alone is asked", 'not row.get("only_reports") and export != NO_RECORD', 'export != NO_RECORD'),
 (I+"p2_runs.py", "`ask` doesn't look for the table", '        lost = untabled(row)\n        if lost:\n            entry', '        lost = None\n        if lost:\n            entry'),
 (I+"p2_runs.py", "`order` doesn't look for the table", '    lost = untabled(row)\n    if lost:\n        return', '    lost = None\n    if lost:\n        return'),
 (I+"p2_runs.py", "a row with other files than the table's", ' \\\n            or any(row.get(name) != value for name, value in same[0].items())', ''),
 (I+"p2_runs.py", "a row that is there twice", 'if len(same) != 1 or', 'if not same or'),
 (I+"p2_runs.py", "a row without its stream", '("source", "emitted_offer", "stream",', '("source", "emitted_offer",'),
 (I+"p2_runs.py", "the table of E4 under another profile", 'E4_SUITES = {"E4-A4": "a4-pair"}', 'E4_SUITES = {"E4-A4": "a3b-pair"}'),
 (I+"p2_runs.py", "E4 is counted as E3", 'edition = "E4" if suite in E4_SUITES else "E3"', 'edition = "E3"'),
]


def one(job):
    k, (name, what, old, new) = job
    at = OUT / str(k)
    for part in ("compiler/m2", "compiler/m1"):
        shutil.copytree(TREE / part, at / part, ignore=lambda d, names: [n for n in names if n == "frozen" and Path(d).name == "m2"])
    (at / "compiler/m2/frozen").symlink_to(TREE / "compiler/m2/frozen")
    file = at / "compiler/m2" / name
    text = file.read_bytes().decode()
    if text.count(old) != 1:
        return f"{name}: {what}: THE TEXT IS THERE {text.count(old)} TIMES"
    file.write_bytes(text.replace(old, new).encode())
    tests = ["development/stream_compare_test.py"] if name == C else [f"integration/{t}_test.py" for t in ("p2_e4", "p2_gate", "p2_receive_e3", "p2_receive", "p2_runs", "p2_verify")]
    seen = []
    for t in tests:
        p = subprocess.run([sys.executable, "-B", at / "compiler/m2" / t], capture_output=True, text=True, timeout=100)
        if p.returncode:
            seen.append(Path(t).stem + ": " + ", ".join(dict.fromkeys(l.split()[1] for l in p.stderr.splitlines() if l.startswith(("FAIL:", "ERROR:")))))
    shutil.rmtree(at)
    return f"{'seen' if seen else 'NOT SEEN'}  {name}: {what} -> {'; '.join(seen)}"


OUT.mkdir()
with ThreadPoolExecutor(3) as ex:
    rows = list(ex.map(one, enumerate(F)))
print("\n".join(rows)); print(sum(r.startswith("seen") for r in rows), "of", len(rows), "seen")
