#!/usr/bin/env python3
"""Tests of run_sheet.py, on Linux and Windows, without an evaluator: a small Python program plays one with a mishap.
usage: python3 docs/start/test_run_sheet.py          exit 0: all as expected"""
import json, os, pathlib, signal, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
import run_sheet as r
P = pathlib.Path
START = {"batch": "b", "start": "s", "context": {"schedule": "no-external-interruption"}, "grant": {"W": 9, "C": 1}}
PLAYER = r'''
import json, os, subprocess, sys, time
mode = os.environ["MODE"]; out, err = sys.stdout.buffer, sys.stderr.buffer
if sys.argv[1] != os.environ["KEY"] or sys.argv[3] != "program-stdin": err.write(b"called in another way\n"); sys.exit(9)
if mode == "refuses unread": err.write(b"program: no such key\n"); sys.exit(2)
if mode == "jumps to the end": os.lseek(0, 0, os.SEEK_END)
raw = os.read(0, 9) if mode == "reads a part" else b"" if mode in ("reads nothing", "jumps to the end") else sys.stdin.buffer.read()
if len(raw) > 9 and len(raw) != int(sys.argv[4]): sys.exit(9)
label = {"batch": "b", "start": "s", "observer": sys.argv[2]}
def line(**x): return (json.dumps({**label, **x}) + "\n").encode()
def step(n, **x): return line(kind="private-event", committed_prefix_before=n-1, committed_prefix_after=n, **x)
context = {"start_context": {"grant": {"W": 9, "C": 1}}}
steps = [step(n, **context) for n in (1, 2, 3)]; end = line(kind="public-projection", projection={"result": 7})
reader = line(kind="check-reader"); report = line(kind="pre-entry", report={"cause": "missing-required-grant"})
def stopped(cause): return b"".join(steps) + line(kind="public-projection", projection={"stop": {"cause": cause}})
whole = b"".join(steps) + end
say = {"good": whole, "good, without start_context": step(1) + step(2) + end, "reads a part": whole, "check-reader": whole + reader, "reading without its reader": whole, "report": report,
  "cut": b"".join(steps) + line(kind="public-projection", projection={"stop": {"axis": "work"}}), "stop that was asked for": stopped("on purpose"), "stack guard": stopped("stack guard"),
  "nothing": b"", "no end": b"".join(steps), "half a line at the end": whole[:-30], "no last line feed": whole[:-1], "half a line inside": steps[0] + steps[1][:40] + b"\n" + steps[2] + end,
  "a step is lost": steps[0] + steps[2] + end, "two records": whole + end, "a reader nobody asked for": whole + reader, "Windows line ends": whole.replace(b"\n", b"\r\n"), "chatter": b"loading\n" + whole,
  "other label": whole.replace(b'"s"', b'"t"'), "other observer": whole.replace(b"ordinary", b"linked-exact"), "other grant": whole.replace(b"9", b"8"), "refuses after lines": steps[0],
  "another last byte": whole[:-1] + b"X", "byte order mark": b"\xef\xbb\xbf" + whole, "NaN": whole.replace(b"7", b"NaN"), "a member twice": whole.replace(b'"kind"', b'"kind": "other", "kind"'), "no outcome": whole.replace(b'"result"', b'"answer"'),
  "two outcomes": whole.replace(b'"result"', b'"stop": {}, "result"'), "paid work goes down": b"".join(steps) + line(kind="private-event", committed_prefix_before=3, committed_prefix_after=2) + end,
  "report after a step": steps[0] + report, "report without a report": line(kind="pre-entry"), "a number of 5,000 digits": whole.replace(b"7", b"7" * 5000)}.get(mode, whole)
if mode in ("refuses", "refuses unread", "dies like OCaml", "dies like Go", "stack overflow in Go", "a signal ends Go", "exit 2 without a word", "refuses in letters"): say = b""
if mode == "too much": say = b"".join(steps) + line(kind="public-projection", projection={"result": "7" * 10**6})
out.write(say); out.flush()
if mode in ("refuses", "refuses after lines"): err.write(b"program: unknown member grnat at /grnat\n"); sys.exit(2)
if mode == "refuses in letters": err.write("nicht möglich: ⟨1⟩\n".encode()); sys.exit(2)
if mode == "dies like OCaml": err.write(b"Fatal error: exception Out_of_memory\n"); sys.exit(2)
if mode == "dies like Go": err.write(b"panic: out of range\n"); sys.exit(2)
if mode == "stack overflow in Go": err.write(b"runtime: goroutine stack exceeds 1000000000-byte limit\nfatal error: stack overflow\n"); sys.exit(2)
if mode == "a signal ends Go": err.write(b"SIGQUIT: quit\nPC=0x46ce61 m=0 sigcode=0\n"); sys.exit(2)
if mode == "exit 2 without a word": sys.exit(2)
if mode == "exit 3 at the very end": sys.exit(3)
if mode == "a warning": err.write(b"warning: low storage\n")
if mode == "too much beside": err.write(b"x" * 10**6)
if mode == "is killed": err.flush(); os.kill(os.getpid(), 9)
if mode.startswith("hangs"): time.sleep(30 if mode == "hangs" else 1.5)
if mode == "leaves a child": subprocess.Popen([sys.executable, "-c", "import time; time.sleep(1); print('late')"])
if mode == "its child hangs too": subprocess.run([sys.executable, "-c", "import os, sys, time; open(sys.argv[1], 'w').write(str(os.getpid())); time.sleep(30)", os.environ["PID"]])
if mode == "changes its file": open(sys.argv[0], "a").write("# another build\n")
if mode == "changes the start": open(os.environ["START"], "a").write(" ")
if mode == "makes the folder": os.mkdir(os.environ["FOLDER"])
if mode == "writes into the folder":
    os.makedirs(os.environ["FOLDER"], exist_ok=True)
    open(os.path.join(os.environ["FOLDER"], "record.jsonl"), "wb").write(b"{}\n")
'''
F, R, U, NO = "finished", "refused", "unfinished", "no sheet"
WANT = {"good": F, "good, without start_context": F, "check-reader": F, "cut": F, "stop that was asked for": F, "leaves a child": F, "changes the start": F, "fixture key": F, "a number of 5,000 digits": F, "jumps to the end": F, "report": R, "refuses": R, "refuses in letters": R,
  "reading without its reader": U, "a reader nobody asked for": U, "reads a part": U, "refuses unread": U, "refuses after lines": U, "stack guard": U, "nothing": U, "no end": U, "half a line at the end": U, "no last line feed": U,
  "half a line inside": U, "a step is lost": U, "two records": U, "Windows line ends": U, "chatter": U, "other label": U, "other observer": U, "other grant": U, "dies like OCaml": U, "exit 2 without a word": U,
  "exit 3 at the very end": U, "a warning": U, "is killed": U, "too much": U, "hangs": U, "its child hangs too": U, "another last byte": U, "byte order mark": U, "NaN": U, "a member twice": U, "no outcome": U, "two outcomes": U, "paid work goes down": U, "report after a step": U, "report without a report": U,
  "dies like Go": U, "stack overflow in Go": U, "a signal ends Go": U, "reads nothing": U, "too much beside": U, "changes its file": NO, "makes the folder": NO, "writes into the folder": NO}
if os.name == "nt": del WANT["is killed"]      # os.kill there ends a program with exit 9, no signal
count, bad = 0, []
def test(name, ok, got=""):
    global count; count += 1
    if not ok: bad.append(f"{name}: {got}")
def attempt(f, *a):
    try: return f(*a)[0]["ended"]
    except (OSError, ValueError, KeyError, TypeError) as why: return NO if f is r.run else f"no: {why}"
def raised(f, *a):
    try: f(*a)
    except (OSError, ValueError) as why: return why
r.LEAD[:] = [sys.executable, "-B"]; r.SECONDS = 20; r.print = lambda *a: said.append(" ".join(a)); said = []
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    t = P(t); player = t / "player.py"; start = t / "start.json"
    def make(mode, folder="", observer="ordinary"):
        d = dict(START)
        if mode in ("check-reader", "reading without its reader"): d["reading"] = "A"
        if mode == "fixture key": d["fixture_key"] = "own/key"
        if mode == "stop that was asked for": d["context"] = {"schedule": {"cause": "on purpose"}}
        player.write_text(PLAYER, encoding="utf-8"); start.write_bytes(json.dumps(d, indent=1).replace("\n", "\r\n").encode())   # its line ends must stay
        folder = t / (folder or mode); os.environ.update(MODE=mode, KEY=d.get("fixture_key") or "b/s" + ("/A" if "reading" in d else ""), START=str(start), FOLDER=str(folder), PID=str(t / "pid")); raw = start.read_bytes()
        r.MOST = 900_000 if "too much" in mode else 64_000_000; r.SECONDS = 3 if "hangs" in mode else 20
        return folder, raw, attempt(r.run, start, folder, player, observer)
    for mode, want in WANT.items():
        folder, raw, got = make(mode); test(mode, got == want, got)
        test(mode + ": the sheet stands only if there is one", (folder / "run.json").exists() == (got != NO))
        if mode == "writes into the folder": test(mode + ": actor file untouched", (folder / "record.jsonl").read_bytes() == b"{}\n")
        if got != NO: test(mode + ": check", attempt(r.check, folder) == want, attempt(r.check, folder)); test(mode + ": the start as given", (folder / "start.json").read_bytes() == raw)
    pid = (t / "pid").read_text(); time.sleep(0.3)
    if os.name == "nt": test("the hanging child was ended", pid not in subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout)
    else: test("the hanging child was ended", not P(f"/proc/{pid}").exists() or ") Z" in P(f"/proc/{pid}/stat").read_text())
    # the check, with and without a second run
    good, raw, _ = make("good", "a"); test("run again", attempt(r.check, good, player) == F and "It gives the same bytes." in said and not any("ANOTHER" in x for x in said))
    s = json.loads((good / "run.json").read_bytes()); test("the sheet names the program's file", s["program"] == r.mark(player.read_bytes()) and s["exit"] == 0)
    for mode, other in (("cut", "record"), ("a warning", "stderr"), ("exit 3 at the very end", "exit"), ("reads nothing", "taken")):
        os.environ["MODE"] = mode; got = attempt(r.check, good, player); test("run again: " + mode, got == "no: the new run differs in: " + other, got)
    got = attempt(r.check, good, ""); test("run again, PROGRAM is empty", got.startswith("no: "), got)
    os.environ["MODE"] = "good"; player.write_text(PLAYER + "# another build\n", encoding="utf-8"); said.clear(); test("run again, another program", attempt(r.check, good, player) == F and any("ANOTHER" in x for x in said))
    test("a folder is used once", attempt(r.run, start, good, player) == NO and attempt(r.check, good) == F)
    linked = make("good", "o", "linked-exact"); test("the observer linked-exact", linked[2] == F and attempt(r.check, linked[0], player) == F, linked[2])
    test("the folder above isn't there", attempt(r.run, start, t / "none" / "a", t / "no program") == NO and "there is no folder" in str(raised(r.run, start, t / "none" / "a", t / "no program")))
    make("cut", "b")
    for name in ("start.json", "record.jsonl", "stderr.txt", "run.json"):
        kept = (good / name).read_bytes(); other = (t / "b" / name).read_bytes() if name in ("record.jsonl", "run.json") else kept + b" "
        (good / name).write_bytes(other); got = attempt(r.check, good); test(name + " of another run", got.startswith("no: "), got); (good / name).write_bytes(kept)
    sheet = (good / "run.json").read_bytes(); (good / "run.json").write_bytes(sheet[:-5]); test("a sheet cut short", attempt(r.check, good) != F); (good / "run.json").write_bytes(sheet)
    make("nothing", "c"); said.clear(); test("an unfinished run isn't run again, and the check says so", attempt(r.check, t / "c", player) == U and "It didn't finish, so it isn't run again." in said); s = (t / "c/run.json").read_bytes(); (t / "c/run.json").write_bytes(s.replace(b"unfinished", b"finished")); test("a better ending written into the sheet", "the files say unfinished" in attempt(r.check, t / "c"))
    sheet = (good / "run.json").read_bytes(); (good / "run.json").write_bytes(sheet.replace(b"loom-run-3", b"loom-run-4")); got = attempt(r.check, good); test("another kind of sheet", "another kind" in got, got); (good / "run.json").write_bytes(sheet)
    mkdir = P.mkdir; P.mkdir = lambda p, *a, **k: (mkdir(p, *a, **k), (p / "record.jsonl").write_bytes(b"theirs")); got = make("good", "k")[2]; P.mkdir = mkdir   # somebody is faster, or the disk is full: no sheet
    test("a file is there first", got == NO and (t / "k/record.jsonl").read_bytes() == b"theirs" and not (t / "k/run.json").exists(), got); make("good", "l")
    test("a mistyped observer", make("good", "d", "ordinery")[2] == NO and not (t / "d").exists())
    r.LEAD[:] = []; script = t / "x.cmd"; script.write_bytes(b"#!/bin/sh\n"); script.chmod(0o755); test("a script is no program", attempt(r.run, start, t / "e", script) == NO and not (t / "e").exists())
    script.write_bytes(b"@exit 0\r\n"); test("a .cmd file is no program", "is a script" in str(raised(r.run, start, t / "e", script)))
    def tool(mode, folder, **more):
        os.environ["MODE"] = mode
        return subprocess.Popen([sys.executable, "-B", "-c", f"import sys; sys.argv = ['', 'run', {str(start)!r}, {str(t / folder)!r}, {str(player)!r}]; s = open({r.__file__!r}, encoding='utf-8').read().replace('LEAD = []', 'LEAD = [sys.executable]'); exec(compile(s, 'x', 'exec'))"], stderr=subprocess.PIPE, **more)
    p = tool("refuses", "m", stdout=subprocess.DEVNULL); p.communicate(); test("a refusal is exit 2", p.returncode == 2, p.returncode)
    p = tool("good", "p", stdout=subprocess.PIPE); got = p.communicate()[0].decode().split()[-4:]; sheet = (t / "p/run.json").read_bytes()
    test("the two fingerprints that are shown", p.returncode == 0 and got == ["program", json.loads(sheet)["program"]["sha256"], "sheet", r.mark(sheet)["sha256"]], got)
    p = tool("good", "p", stdout=subprocess.PIPE); got = p.communicate(); test("No: is exit 1", p.returncode == 1 and got[1].startswith(b"No: "), (p.returncode, got))
    p = tool("refuses in letters", "n", stdout=subprocess.PIPE, env={**os.environ, "MODE": "refuses in letters", "PYTHONIOENCODING": "ascii"}); got = p.communicate(); test("a letter that the console can't show", p.returncode == 2 and b"\\u27e8" in got[0], got)
    if os.name != "nt":            # the tool itself is ended from outside
        signal.signal(signal.SIGINT, signal.default_int_handler); signal.signal(signal.SIGHUP, signal.SIG_DFL)   # a shell's & or nohup would hand them on ignored
        for name in ("SIGTERM", "SIGHUP", "SIGQUIT", "SIGINT"):
            (t / "pid").unlink(missing_ok=True); p = tool("its child hangs too", name)
            for _ in range(200): time.sleep(0 if (t / "pid").exists() and (t / "pid").read_text() else 0.05)
            pid = (t / "pid").read_text() if (t / "pid").exists() else "1"; p.send_signal(getattr(signal, name)); p.communicate(); time.sleep(0.3)
            test(name + ": no sheet, no folder", p.returncode == 1 and not (t / name).exists()); test(name + ": nothing goes on", not P(f"/proc/{pid}").exists() or ") Z" in P(f"/proc/{pid}/stat").read_text())
        p = tool("exit 3 at the very end", "g", stdout=subprocess.DEVNULL, preexec_fn=lambda: signal.signal(signal.SIGCHLD, signal.SIG_IGN)); p.communicate(); test("the caller ignores SIGCHLD", p.returncode == 3, p.returncode)
        p = tool("good", "h", preexec_fn=lambda: os.close(1)); got = p.communicate()[1]; test("no standard output", p.returncode == 0, got)
        p = tool("hangs a little", "i", stdout=subprocess.DEVNULL, preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN)); time.sleep(0.5); p.send_signal(signal.SIGHUP); p.communicate(); test("nohup", p.returncode == 0, p.returncode)
        start.write_bytes(start.read_bytes().replace(b'"b"', '"ä"'.encode())); p = tool("good", "j", stdout=subprocess.DEVNULL, env={**os.environ, "MODE": "good", "KEY": "ä/s", "LC_ALL": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}); got = p.communicate()[1]
        test("a letter in the key, whatever the locale", p.returncode == 3 and (t / "j/run.json").exists(), got)      # unfinished: the player always writes the label b
print("\n".join(bad)); print(f"{count - len(bad)} as expected, {len(bad)} not"); sys.exit(1 if bad else 0)
