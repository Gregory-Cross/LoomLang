"""plant.py FOLDER TEST.py... : plants one fault at a time in a copy of FOLDER/run_sheet.py and runs the tests on it. Four at once.
A place that isn't there exactly once is reported, not counted."""
import pathlib, shutil, subprocess, sys, tempfile, concurrent.futures as cf
P = pathlib.Path; src = P(sys.argv[1]); tests = sys.argv[2:]; tool = (src/"run_sheet.py").read_text(encoding="utf-8")
F = [("a last byte that is no line feed passes", 'need(lines.endswith(b"\\n"), "missing final LF")', "pass"),
 ("result and stop together pass", "& x[\"projection\"].keys()) == 1", "& x[\"projection\"].keys()) >= 1"),
 ("NaN passes", "parse_constant=lambda _: need(False, \"non-JSON number\")", "parse_constant=str"),
 ("a member twice passes", 'need(len(d) == len(items), "repeated JSON member"); ', ""),
 ("the paid work may go down", "need(type(after) is int and after >= paid, ", "need(type(after) is int, "),
 ("a report after paid steps passes", "need(n == 1 and type(x.get(\"report\")) is dict", "need(type(x.get(\"report\")) is dict"),
 ("the second run may read less", '"stopped", "taken")', '"stopped")'),
 ("the second run may end with another exit", '("exit", "record", "stderr", "stopped", "taken")', '("record", "stderr", "stopped", "taken")'),
 ("the second run may complain otherwise", '("exit", "record", "stderr", "stopped", "taken")', '("exit", "record", "stopped", "taken")'),
 ("a folder that appears during the run is used", "folder.mkdir()", "folder.mkdir(exist_ok=True)"),
 ("run.json is written first", 'publish(folder, {**{n: files[k] for k, n in KEPT.items()}, "run.json": sheet})', 'publish(folder, {"run.json": sheet, **{n: files[k] for k, n in KEPT.items()}})'),
 ("a program that writes too much and ends at once passes", '            if much(): stopped = "size"\n', ""),
 ("a Go panic counts as a refusal", "|panic: |", "|"),
 ("a stack overflow in Go counts as a refusal", "|fatal error: )", ")"),
 ("the key loses its reading", 'k += "/"+d["reading"] if "reading" in d else ""; ', ""),
 ("the key ignores fixture_key", 'd.get("fixture_key") or ', ""),
 ("a wrong number of bytes is handed over", "str(len(raw))]", "str(len(raw)+1)]"),
 ("the program is called with another word", '"program-stdin", str(', '"program", str('),
 ("numbers of more than 4,300 digits fail", "sys.set_int_max_str_digits(0)", "pass"),
 ("a refusal ends the tool with 0", '"refused": 2,', '"refused": 0,'),
 ("an unfinished run is told as exit 0 by the tool", '"unfinished": 3}', '"unfinished": 0}'),
 ("another kind of sheet is taken", 'need(s["format"] == "loom-run-3", "run.json is another kind of sheet")', "pass"),
 ("a letter that the console can't show stops the tool", 'f and f.reconfigure(errors="backslashreplace")', "pass"),
 ("the sheet names the start as the program", '"program": mark(build)', '"program": mark(raw)'),
 ("a closed terminal leaves the program running", '"SIGTERM", "SIGHUP", "SIGQUIT"', '"SIGTERM", "SIGQUIT"'),
 ("a byte order mark passes", "json.loads(raw.decode(), ", "json.loads(raw, "),
 ("an empty PROGRAM is passed over", "elif program is not None:", "elif program:"),
 ("a file that is there already is replaced", '.open("xb") as f: f.write(b)\n\ndef run', '.open("wb") as f: f.write(b)\n\ndef run')]
def one(f):
    name, a, b = f
    if tool.count(a) != 1: return name, f"NOT PLANTED: the place is there {tool.count(a)} times"
    d = P(tempfile.mkdtemp()); [shutil.copy(src/t, d) for t in tests]; (d/"run_sheet.py").write_text(tool.replace(a, b), encoding="utf-8")
    try:
        for t in tests:
            p = subprocess.run([sys.executable, "-B", t], cwd=d, capture_output=True, text=True)
            if p.returncode: return name, "seen by " + t + ": " + "; ".join(x for x in p.stdout.splitlines()[:-1] if ":" in x or "FAIL" in x)[:110]
        return name, "NOT SEEN"
    finally: shutil.rmtree(d)
with cf.ThreadPoolExecutor(4) as e: R = list(e.map(one, F))
for n, r in R: print(f"{n}: {r}")
print(sum(r.startswith("seen") for _, r in R), "seen,", sum(r == "NOT SEEN" for _, r in R), "not seen,", sum(r.startswith("NOT P") for _, r in R), "not planted")
