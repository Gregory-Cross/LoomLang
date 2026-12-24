"""judge_faults.py TREE WORK : my own faults in the judges and the gate, one at a time, in a copy of compiler/. Which kept test sees each? (seen by none = a hole)"""
import sys, subprocess, pathlib, shutil
from concurrent.futures import ThreadPoolExecutor
P = pathlib.Path; TREE, WORK = P(sys.argv[1]).resolve(), P(sys.argv[2]).resolve(); WORK.mkdir(exist_ok=True); D = "m2/development/"; I = "m2/integration/"; E = "m2/editions/E4/tests/"
TESTS = [("m2/development", "broken_off_test"), ("m2/development", "stream_compare_test"), ("m2/development", "long_rows_test"), (I, "p2_e4_test"), (I, "p2_gate_test"), (I, "p2_runs_test"), (I, "p2_verify_test"), (I, "p2_receive_e3_test"), (E, None)]
F = [
 ("a1: the account limit isn't known as a limit", "m2/a1_compare.py", 'b"account capacity",', ''),
 ("a1: exit 2 with some output counts as a refusal", "m2/a1_compare.py", "return bool(out) or not err.strip()", "return not err.strip()"),
 ("a1: after its own stop anything may follow", "m2/a1_compare.py", '''("stop" not in after["projection"] or "result" in after["projection"]))''', "False)"),
 ("a1: any two names of a limit fit together", "m2/a1_compare.py", "lines[1]==lines[3] and lines[1] in E4_LIMITS", "lines[1] in E4_LIMITS"),
 ("stream: a division's numbers may stand in another order", D + "stream_compare.py", '''["quotient", "remainder"][:parts] or sum''', '''["quotient", "remainder"][:parts] and sum'''),
 ("stream: a division by zero may name its own pair in a slot", D + "stream_compare.py", "any(slot in new for slot in one[\"slots\"])", "False"),
 ("stream: a refusal counts without a word", D + "stream_compare.py", ''' and image["stderr"]["bytes"] > 0''', ""),
 ("stream: the depth is that of the oldest images, not the manifest's", D + "stream_compare.py", '''DEPTH = static["source_set"]["stack"]["D"]''', "DEPTH = DEPTH"),
 ("long rows: the image's own zero isn't counted", D + "long_rows.py", " + (divides and not zero)", ""),
 ("long rows: a division's two numbers aren't counted", D + "long_rows.py", '1 + len(made.get("natural_stages", ()))', "1"),
 ("long rows: variables of a chosen head aren't counted", D + "long_rows.py", 'self.owners += len(record["selected"]["substitution"])', "self.owners += 0"),
 ("gate: the row's stream needn't be the table's", I + "p2_runs.py", "or any(row.get(name) != value for name, value in same[0].items())", "or any(row.get(name) != value for name, value in same[0].items() if name != 'stream')"),
 ("gate: ask doesn't look at the table again", I + "p2_runs.py", "        lost = untabled(row)\n        if lost:\n            entry.update(part", "        lost = None\n        if lost:\n            entry.update(part"),
 ("gate: a row of edition 4 needs no table if it is a long one", I + "p2_runs.py", 'if row["suite"] not in E4_SUITES:', 'if row["suite"] != "E4-A4":'),
 ("gate: xor is no word of edition 4", I + "p2_resolve.py", '"and", "or", "xor")', '"and", "or")'),
 ("gate: the screen doesn't look at shr", I + "p2_receive_e3.py", '"shl", "shr", "and"', '"shl", "and"'),
 ("runner: a crash with a wrong beginning stays incomplete", E + "run.py", "        elif v == \"incomplete\":\n            done[i]", "        elif False:\n            done[i]"),
 ("runner: its own stop may stand at any event as a stack guard", E + "run.py", 'if due["event"] == "call" else ("memory guard",)', 'if True else ("memory guard",)'),
 ("runner: the wrong exit of a right record is a match", E + "run.py", "    if code == 0:\n        if len(out)", "    if code != 2:\n        if len(out)"),
]
def one(job):
    k, (name, f, old, new) = job; d = WORK / ("j%d" % k); shutil.rmtree(d, ignore_errors=True); shutil.copytree(TREE / "compiler", d / "compiler"); shutil.copytree(TREE / "reference/ocaml", d / "reference/ocaml", ignore=shutil.ignore_patterns("*.json"))
    p = d / "compiler" / f; t = p.read_bytes().decode()
    if t.count(old) != 1: return name, "the text stands %d times" % t.count(old)
    p.write_bytes(t.replace(old, new).encode()); seen = []
    for w, m in TESTS:
        a = [sys.executable, "-B", "-m", "unittest", m] if m else [sys.executable, "-B", "run_test.py"]
        q = subprocess.run(a, cwd=d / "compiler" / w, capture_output=True, text=True, timeout=120)
        if q.returncode: seen.append(m or "run_test")
    q = subprocess.run([sys.executable, "-B", "-c", "import a4_ends,sys;sys.exit(bool(a4_ends.messages()))"], cwd=d / "compiler/m2/development", capture_output=True)
    if q.returncode: seen.append("a4_ends messages")
    shutil.rmtree(d); return name, ", ".join(seen) or "NOT SEEN"
if __name__ == "__main__":
    pick = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(-1, len(F))
    jobs = [(k, ("no fault", "m2/a1_compare.py", "import re\nfrom pathlib", "import re\nfrom pathlib") if k < 0 else F[k]) for k in pick]
    with ThreadPoolExecutor(3) as ex: [print("%-70s %s" % r, flush=True) for r in ex.map(one, jobs)]
