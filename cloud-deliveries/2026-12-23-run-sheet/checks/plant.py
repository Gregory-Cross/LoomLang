"""Plant one fault at a time in run_sheet.py and see that test_run_sheet.py fails. usage: python3 plant.py FOLDER-WITH-BOTH-FILES"""
import concurrent.futures as cf, os, pathlib, shutil, subprocess, sys, tempfile
P = pathlib.Path; here = P(sys.argv[1]); text = (here / "run_sheet.py").read_text(encoding="utf-8")
FAULTS = {
 "says finished after a timeout or too much": ('if s["stopped"]: return "unfinished"', 'if False: return "unfinished"'),
 "never ends a run that hangs": ('"time" if time.monotonic() > late else', '"time" if False else'),
 "no bound on the output": ('> MOST\n', '> MOST * 10**6\n'),
 "doesn't ask how far the start was read": ('if s["taken"] != s["start"]["bytes"]:', 'if False:'),
 "any exit 2 is a refusal": ('and said and not CRASH.search(words)', ''),
 "a crash with words is a refusal": (' and not CRASH.search(words)', ''),
 "a refusal may have lines": ('s["exit"] == 2 and not lines', 's["exit"] == 2'),
 "the exit code is ignored": ('if s["exit"] != 0 or words:', 'if words:'),
 "words at exit 0 are ignored": ('if s["exit"] != 0 or words:', 'if s["exit"] != 0:'),
 "a last line without its line feed": ('lines[:-1].split(b"\\n")', 'lines.rstrip(b"\\n").split(b"\\n")'),
 "line ends of Windows": ('b"\\r" not in line and ', ''),
 "labels aren't compared": ('all(x[k] == v for k, v in label.items())', 'True'),
 "the grant isn't compared": ('.get("grant", d["grant"]) == d["grant"]', '.get("grant", 0) != ""'),
 "a grant is demanded (edition 4 has none)": ('.get("grant", d["grant"]) == d["grant"]', '.get("grant") == d["grant"]'),
 "a lost step": ('need(x.get("committed_prefix_before", paid) == paid, "a paid step is missing before it"); ', ''),
 "lines after the end": ('need(last not in ENDS or', 'need(True or'),
 "no end is asked for": ('need(last in (("check-reader"', 'need(True or last in (("check-reader"'),
 "the reader of edition 1 is forgotten": ('("check-reader" if "reading" in d else "public-projection")', '"public-projection"'),
 "every reader is an end": ('(("check-reader" if "reading" in d else "public-projection"), "pre-entry")', 'ENDS'),
 "a stack guard is an end": ('need(cause is None or', 'need(True or'),
 "no stop is an end": ('type(plan) is dict and', 'False and'),
 "a report is a finished run": ('if last == "pre-entry" else', 'if False else'),
 "the program's file isn't looked at again": ('need(program.read_bytes() == build,', 'need(True,'),
 "scripts are taken": ('need(LEAD or build[:2]', 'need(True or build[:2]'),
 "the start is read a second time": ('for k, n in KEPT.items(): (folder / n).write_bytes(files[k])', 'files["start"] = P(start).read_bytes()\n    for k, n in KEPT.items(): (folder / n).write_bytes(files[k])'),
 "the start is saved with other line ends": ('.write_bytes(files[k])', '.write_bytes(files[k].replace(b"\\r\\n", b"\\n"))'),
 "a folder is used twice": ('folder.mkdir()', 'folder.mkdir(exist_ok=True)'),
 "a failed run leaves its folder": ('folder.rmdir(); raise', 'raise'),
 "the check doesn't compare digests": ('need(mark(files[k]) == s[k],', 'need(True,'),
 "the check believes the sheet": ('need(ended == s["ended"],', 'need(True,'),
 "a different second run is no matter": ('need(not other,', 'need(True,'),
 "another program isn't mentioned": ('"ANOTHER program than the sheet names."', '"the same program."'),
 "the sheet names python and not the program": ('"program": mark(build)', '"program": mark(P(sys.executable).read_bytes())'),
 "any observer is taken": ('need(observer in ("ordinary", "linked-exact")', 'need(True'),
 "children live on": ('if os.name != "nt": os.killpg(p.pid, signal.SIGKILL)', 'if False: pass'),
 "the tool dies without ending the program": ('for name in ("SIGTERM", "SIGHUP", "SIGQUIT", "SIGBREAK"):', 'for name in ():'),
 "a caller that ignores SIGCHLD": ('signal.signal(signal.SIGCHLD, signal.SIG_DFL)', 'pass'),
 "nohup is undone": (' != signal.SIG_IGN:', ' != 0:'),
 "the key in the letters of the locale": ('k if os.name == "nt" else k.encode()', 'k'),
 "no standard output": ('f and f.reconfigure', 'f.reconfigure'),
 "a second run is left out in silence": ('print("It didn\'t finish, so it isn\'t run again.")', 'pass'),
}
def run(item):
    name, (old, new) = item
    if text.count(old) != 1: return name, None, f"stands {text.count(old)} times"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        t = P(t); (t / "run_sheet.py").write_text(text.replace(old, new), encoding="utf-8"); shutil.copy(here / "test_run_sheet.py", t)
        try: p = subprocess.run([sys.executable, "-B", str(t / "test_run_sheet.py")], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        except subprocess.TimeoutExpired: return name, True, "the tests don't end"
        return name, p.returncode != 0, (p.stdout + p.stderr).strip().splitlines()[0][:110]
missed = 0
with cf.ThreadPoolExecutor(3 * (os.cpu_count() or 2)) as e:
    for name, seen, first in e.map(run, FAULTS.items()): missed += not seen; print("seen  " if seen else "MISSED", name, "|", first)
print(len(FAULTS) - missed, "of", len(FAULTS), "faults seen"); sys.exit(1 if missed else 0)
