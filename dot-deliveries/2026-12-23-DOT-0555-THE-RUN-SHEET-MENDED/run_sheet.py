#!/usr/bin/env python3
"""Run a start and keep the run record together: the start, the lines and the run sheet. Or check such a folder.
  python3 run_sheet.py run START.json NEW-FOLDER PROGRAM [ordinary|linked-exact]
  python3 run_sheet.py check FOLDER [PROGRAM]          with PROGRAM the start is also run again
PROGRAM is one program file that is called like the reference evaluator: PROGRAM KEY OBSERVER program-stdin BYTES.
Exit 0: finished. 1: no sheet, or something doesn't fit. 2: the start was refused. 3: the run didn't finish. RUN-SHEET.md says what that means."""
import hashlib, json, os, pathlib, re, signal, subprocess, sys, tempfile, time
P = pathlib.Path
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)   # numbers of any size
SECONDS, MOST = 60, 64_000_000     # a run may take so long, and write so many bytes to each of its two outputs
LEAD = []                          # only the tests set this: what starts their players, which are Python programs
KEPT = {"start": "start.json", "record": "record.jsonl", "stderr": "stderr.txt"}
ENDS = ("public-projection", "check-reader", "pre-entry")   # the kinds of a last line. check-reader: only for a start with a `reading` (edition 1)
CRASH = re.compile(rb"(?m)^(Fatal error: exception |Traceback |panic: )")   # OCaml and Go end so with exit 2, like a refusal

def need(ok, why):
    if not ok: raise ValueError(why)
def pairs(items): d = dict(items); need(len(d) == len(items), "repeated JSON member"); return d
def parse(raw): return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: need(False, "non-JSON number"))
def mark(raw): return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def key(raw):
    try: d = json.loads(raw); k = d.get("fixture_key") or d["batch"]+"/"+d["start"]; k += "/"+d["reading"] if "reading" in d else ""; k.encode(); need("\0" not in k, k); return k
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError): return "start/unread"   # the evaluator names the fault

def stop(p):
    """End the program and what it started. Not found: a child in a session of its own, and on Windows one whose parent has already ended."""
    try:
        if os.name != "nt": os.killpg(p.pid, signal.SIGKILL)
        elif p.poll() is None: subprocess.run([os.environ.get("SYSTEMROOT", r"C:\Windows") + r"\System32\taskkill.exe", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    except OSError: pass
    p.kill(); p.wait()

def ask(raw, observer, program):
    """Run the start. Gives what was seen: the sheet without its verdict, and the bytes of the three files."""
    program = P(os.path.abspath(program)); build = program.read_bytes()   # this very file is started: no search, and no .exe added
    need(LEAD or build[:2] != b"#!" and program.suffix.lower() not in (".bat", ".cmd"), "PROGRAM is a script: the sheet would not name what the script starts")
    with tempfile.TemporaryFile(buffering=0) as give, tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:   # not in the folder, where somebody could change them
        give.write(raw); give.seek(0); stopped = None
        k = key(raw); call = [*LEAD, str(program), k if os.name == "nt" else k.encode(), observer, "program-stdin", str(len(raw))]
        p = subprocess.Popen(call, executable=call[0], stdin=give, stdout=out, stderr=err, start_new_session=os.name != "nt")
        try:
            late = time.monotonic() + SECONDS; much = lambda: max(os.fstat(f.fileno()).st_size for f in (out, err)) > MOST
            while p.poll() is None and not stopped:
                try: p.wait(0.05)
                except subprocess.TimeoutExpired: stopped = "time" if time.monotonic() > late else "size" if much() else None
            if much(): stopped = "size"
        finally: stop(p)
        taken = give.tell()        # the program moved this place forward: how far it read the start
        files = {"start": raw, "record": out.seek(0) or out.read(), "stderr": err.seek(0) or err.read()}
    need(program.read_bytes() == build, "the program's file was changed during the run")
    return {"format": "loom-run-3", "observer": observer, "program": mark(build), "exit": p.returncode, "stopped": stopped, "taken": taken, **{k: mark(b) for k, b in files.items()}}, files

def verdict(s, files):
    """How the run ended, and why it counts as that. Only from what is kept, so that a check comes to it again."""
    lines, words = files["record"], files["stderr"]
    if s["stopped"]: return "unfinished", f"stopped after {SECONDS} s" if s["stopped"] == "time" else f"stopped: it wrote more than {MOST} bytes"
    if s["taken"] != s["start"]["bytes"]: return "unfinished", "the program didn't read the whole start"
    said = words.decode(errors="replace").strip()
    if s["exit"] == 2 and not lines and said and not CRASH.search(words): return "refused", said[-600:]
    if s["exit"] != 0 or words: return "unfinished", f"exit {s['exit']}. {said[-600:]}"
    n = paid = 0; last = None
    try:
        need(lines.endswith(b"\n"), "missing final LF")
        d = json.loads(files["start"]); label = {"batch": d["batch"], "start": d["start"], "observer": s["observer"]}; plan = d["context"]["schedule"]
        for n, line in enumerate(lines[:-1].split(b"\n"), 1):   # without its last line feed the last line is no JSON here
            x = parse(line); need(b"\r" not in line and all(x[k] == v for k, v in label.items()), "it isn't a line of this start")
            need(x.get("start_context", {}).get("grant", d["grant"]) == d["grant"], "it has another grant than the start")
            before = x.get("committed_prefix_before", paid); need(type(before) is int and before == paid, "a paid step is missing before it"); after = x.get("committed_prefix_after", paid); need(type(after) is int and after >= paid, "paid prefix went backwards"); paid = after
            if x["kind"] == "public-projection": need(type(x.get("projection")) is dict and len({"result", "stop", "failure"} & x["projection"].keys()) == 1, "missing or conflicting terminal outcome")
            need(last not in ENDS or (last, x["kind"]) == ENDS[:2], "it stands after the end"); last = x["kind"]
        need(last in (("check-reader" if "reading" in d else "public-projection"), "pre-entry"), "it is the last, but no end")
        if last == "pre-entry": need(n == 1 and type(x.get("report")) is dict, "pre-entry must be one report")
        cause = x.get("projection", {}).get("stop", {}).get("cause"); need(cause is None or type(plan) is dict and plan["cause"] == cause, f"a stop that the start didn't ask for: {cause}")
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError) as why: return "unfinished", f"line {n}: {why}"
    return ("refused", json.dumps(x["report"])) if last == "pre-entry" else ("finished", json.dumps(x.get("projection", x), ensure_ascii=False)[:600])

def publish(folder, files):
    """Exclusive publication: no replace, no following inserted file symlinks."""
    if os.name == "nt":
        with tempfile.TemporaryDirectory(dir=folder.parent) as stage:
            temp = P(stage) / "run"; temp.mkdir()
            for n, b in files.items():
                with (temp / n).open("xb") as f: f.write(b)
            temp.rename(folder)    # Windows refuses an existing destination
        return
    folder.mkdir(); fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        def same(): need(os.path.samestat(folder.lstat(), os.fstat(fd)), "run folder was exchanged")
        for n, b in files.items():
            same()
            with os.fdopen(os.open(n, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd), "wb") as f: f.write(b)
        same()
    finally: os.close(fd)

def run(start, folder, program, observer="ordinary"):
    raw = P(start).read_bytes(); need(observer in ("ordinary", "linked-exact"), f"no observer {observer}")
    folder = P(folder); need(not os.path.lexists(folder), "run folder already exists")
    s, files = ask(raw, observer, program)
    s["ended"], why = verdict(s, files)
    sheet = (json.dumps(s, indent=1) + "\n").encode()
    publish(folder, {**{n: files[k] for k, n in KEPT.items()}, "run.json": sheet})   # last
    return s, why, mark(sheet)["sha256"]

def check(folder, program=None):
    folder = P(folder); sheet = (folder / "run.json").read_bytes(); s = parse(sheet); need(s["format"] == "loom-run-3", "run.json is another kind of sheet")
    files = {k: (folder / n).read_bytes() for k, n in KEPT.items()}
    for k, n in KEPT.items(): need(mark(files[k]) == s[k], f"{n} isn't the file that the sheet names")
    ended, why = verdict(s, files); need(ended == s["ended"], f"the sheet says {s['ended']}, but the files say {ended}: {why}")
    print("The files are those that the sheet names.")
    if program and ended == "unfinished": print("It didn't finish, so it isn't run again.")
    elif program:
        again, _ = ask(files["start"], s["observer"], program)
        print("Run again with", "the same program." if again["program"] == s["program"] else "ANOTHER program than the sheet names.")
        other = [k for k in ("exit", "record", "stderr", "stopped", "taken") if again[k] != s[k]]; need(not other, "the new run differs in: " + ", ".join(other)); print("It gives the same bytes.")
    return s, why, mark(sheet)["sha256"]

def main(a):
    need(a[:1] == ["run"] and len(a) in (4, 5) or a[:1] == ["check"] and len(a) in (2, 3), __doc__)
    s, why, sheet = (run if a[0] == "run" else check)(*a[1:])
    print(f"{s['ended']}: {why}\nprogram {s['program']['sha256']}\nsheet   {sheet}"); return {"finished": 0, "refused": 2, "unfinished": 3}[s["ended"]]
if __name__ == "__main__":
    for f in (sys.stdout, sys.stderr): f and f.reconfigure(errors="backslashreplace")   # not every output can take every letter
    for name in ("SIGTERM", "SIGHUP", "SIGQUIT", "SIGBREAK"):   # so that the program is ended too. nohup stays as it is
        if hasattr(signal, name) and signal.getsignal(getattr(signal, name)) != signal.SIG_IGN: signal.signal(getattr(signal, name), lambda *_: sys.exit("No sheet: ended from outside"))
    if hasattr(signal, "SIGCHLD"): signal.signal(signal.SIGCHLD, signal.SIG_DFL)   # if the caller ignored it, every exit code would read 0
    try: sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as why: sys.exit(f"No: {why}")
    except KeyboardInterrupt: sys.exit("No sheet: ended from outside")
