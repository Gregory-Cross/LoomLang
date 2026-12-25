#!/usr/bin/env python3
"""Run a start whose record is too long to keep: count the record and print the ending. Linux only.
usage: python3 docs/start/stream-loop.py BUILD START.json [SECONDS]   (BUILD: the folder made by linux-quickstart.py; it ends a run after 120 s, or SECONDS)"""
import json, pathlib, resource, subprocess, sys, tempfile, threading
SECONDS, MEMORY = 120, 4 << 30
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)   # numbers of any size
if len(sys.argv) == 4 and sys.argv[3].isdecimal() and 0 < int(sys.argv[3]) < 10**6: SECONDS = int(sys.argv.pop())
if len(sys.argv) != 3: raise SystemExit(__doc__)
data = pathlib.Path(sys.argv[2]).read_bytes()
try: doc = json.loads(data); key = doc["batch"] + "/" + doc["start"]
except (ValueError, KeyError, TypeError): key = "start/unread"   # the evaluator names the fault
with tempfile.TemporaryFile() as start, tempfile.TemporaryFile() as said:
    start.write(data); start.seek(0)
    run = subprocess.Popen([str(pathlib.Path(sys.argv[1]).resolve() / "evaluator"), key, "ordinary", "program-stdin", str(len(data))],
                           stdin=start, stdout=subprocess.PIPE, stderr=said, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY)))
    late = []; clock = threading.Timer(SECONDS, lambda: (late.append(1), run.kill())); clock.start()
    size = lines = 0; last = paid = b""
    for line in run.stdout:
        size += len(line); lines += 1; last = line
        if b'"committed_pair"' in line: paid = line
    code = run.wait(); clock.cancel(); said.seek(0); words = said.read().decode(errors="replace").strip()
if late: raise SystemExit(f"No answer: the run took more than {SECONDS} s and was ended from outside.")
if code == 2: raise SystemExit("Refused: " + words)
if code or not last.endswith(b"\n"): raise SystemExit(f"No answer: the evaluator broke off with exit code {code}. {words}")
end = json.loads(last)
if end["kind"] == "pre-entry": raise SystemExit(f"Refused before the run: {end['report']['cause']}")
end = end["projection"]; work, construction = json.loads(paid)["committed_pair"] if paid else (0, 0)
if "result" in end: print("Result:", end["result"])
elif end.get("stop", {}).get("axis") in ("work", "construction"): print("Stopped:", end["stop"]["axis"], "ran out")
else: print("No rule fits:" if "failure" in end else "Ended:", json.dumps(end.get("failure", end), ensure_ascii=False))
print(f"Paid in all: {work} work and {construction} construction.\nThe record had {lines} lines and {size} bytes. It was not kept.")
