"""mishaps.py --freeze | TOOL.py REAL-EVALUATOR FIRST.json : forty mishaps through the command line.
Answer of a case: exit of `run`, is there a folder with a run.json, exit of `check`, exit of `check` with the program. '-' means not asked."""
import json, os, pathlib, resource, signal, subprocess, sys, tempfile, time
P = pathlib.Path; HERE = P(__file__).resolve().parent; CASES = []
def case(want, text):
    def add(f): CASES.append((want, text, f)); return f
    return add
class Lab:
    def __init__(L, tool, ev, first):
        L.t = P(tempfile.mkdtemp(prefix="lab ")); L.tool, L.ev, L.first = str(P(tool).resolve()), str(P(ev).resolve()), P(first).read_bytes()
        L.pl = L.t/"player"; subprocess.run(["gcc", "-O1", "-w", "-o", L.pl, HERE/"player.c"], check=True)
        L.start = L.t/"first.json"; L.start.write_bytes(L.first); k = json.loads(L.first); key = k["batch"]+"/"+k["start"]
        L.rec = subprocess.run([L.ev, key, "ordinary", "program-stdin", str(len(L.first))], input=L.first, capture_output=True).stdout; L.lines = L.rec.splitlines(True); L.n = 0; L.kept = None
    def go(L, *a, **kw):
        kw = {"capture_output": True, **kw}; return subprocess.run([sys.executable, "-B", L.tool, *map(str, a)], **kw)
    def play(L, rec=None, mode="", start=None, prog=None, folder=None, again=None, env={}, **kw):
        """run, check, check with a program; `again` names another program for the last"""
        L.n += 1; f = P(folder or L.t/f"out{L.n}"); r = L.t/f"rec{L.n}"; r.write_bytes(L.rec if rec is None else rec); e = {**os.environ, "MODE": mode, "REC": str(r), **env}; L.env, L.f = e, f
        p = L.go("run", start or L.start, f, prog or L.pl, env=e, **kw); L.p = p; has = (f/"run.json").exists()
        c = L.go("check", f) if has else None; L.c = c; d = L.go("check", f, again or prog or L.pl, env=e) if has else None; L.d = d
        return f"{p.returncode} {'sheet' if has else 'none'} {c.returncode if c else '-'} {d.returncode if d else '-'}"
free = lambda L: next(i for i, l in enumerate(L.lines[:-1]) if (d := json.loads(l)).get("committed_prefix_before") == d.get("committed_prefix_after"))
def with_first(L): L.start, L.rec, L.lines = L.kept
def with_free(L):   # corrected after the first run: first.json has no line that pays nothing, so these two cases take a start that has one
    L.kept = L.kept or (L.start, L.rec, L.lines); L.start = P(L.tool).parents[2]/"compiler/m2/editions/E3/tests/documents/a-branch-variable-keeps-the-visit-of-its-own-analysis.json"; b = L.start.read_bytes(); d = json.loads(b); L.rec = subprocess.run([L.ev, d["batch"]+"/"+d["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True).stdout; L.lines = L.rec.splitlines(True)
real = lambda L, **k: L.play(prog=L.ev, **k)

# the run
@case("3 sheet 3 3", "a byte order mark before the first line")
def _(L): return L.play(b"\xef\xbb\xbf" + L.rec)
@case("3 sheet 3 3", "the lines come as UTF-16")
def _(L): return L.play(L.rec.decode().encode("utf-16"))
@case("0 sheet 0 1", "a line in the middle that pays nothing is lost: only the second run can tell")
def _(L): with_free(L); i = free(L); return L.play(b"".join(L.lines[:i]+L.lines[i+1:]), again=L.ev)
@case("0 sheet 0 1", "a line that pays nothing stands twice: only the second run can tell")
def _(L): with_free(L); i = free(L); return L.play(b"".join(L.lines[:i+1]+L.lines[i:]), again=L.ev)
@case("0 sheet 0 1", "one digit of the result is another (7 to 5): only the second run can tell")
def _(L): return L.play(L.rec.replace(b'"result":7', b'"result":5'), again=L.ev)
@case("3 sheet 3 3", "4096 zero bytes inside, as after a loss of power")
def _(L): return L.play(L.lines[0] + bytes(4096) + b"".join(L.lines[1:]))
@case("3 sheet 3 3", "an empty line after the last")
def _(L): return L.play(L.rec + b"\n")
@case("3 sheet 3 3", "an empty line before the first")
def _(L): return L.play(b"\n" + L.rec)
@case("3 sheet 3 3", "the lines go to the error output, nothing to the other")
def _(L): return L.play(mode="to stderr")
@case("3 sheet 3 3", "exit 2 and the only words are blanks")
def _(L): return L.play(mode="blank words")
@case("3 sheet 3 3", "exit 1 with words like a refusal")
def _(L): return L.play(mode="exit 1")
@case("3 sheet 3 3", "a Rust program panics (exit 101)")
def _(L): return L.play(mode="rust")
@case("0 sheet 0 1", "the program gives another number at each run")
def _(L):
    at = L.rec.index(b'"later_readable_state":{}'); rec = L.rec[:at] + b'"x":123456,' + L.rec[at:]
    return L.play(rec, "random", env={"AT": str(at+4)})
@case("0 sheet 0 0", "the lines have exactly 64,000,000 bytes, the most allowed")
def _(L): return L.play(L.rec[:-1] + b" "*(64_000_000-len(L.rec)) + b"\n")
@case("3 sheet 3 3", "one byte more than that")
def _(L): return L.play(L.rec[:-1] + b" "*(64_000_001-len(L.rec)) + b"\n")
@case("0 sheet 0 0", "a daemon in a session of its own writes a line a second later: not in the record")
def _(L): return L.play(mode="daemon")
@case("0 sheet 0 0", "the program cuts its own input file to nothing after reading it: start.json is whole")
def _(L): a = L.play(mode="cuts input"); return a if (L.f/"start.json").read_bytes() == L.first else "start.json " + a
# the program
@case("1 none - -", "the program moves its own file away while it runs")
def _(L): q = L.t/"mover"; q.write_bytes(L.pl.read_bytes()); q.chmod(0o755); return L.play(mode="loses its exe", prog=q, env={"SELF": str(q), "ASIDE": str(L.t/"moved")})
@case("1 none - -", "the program's file has no right to be run")
def _(L): q = L.t/"noright"; q.write_bytes(L.pl.read_bytes()); q.chmod(0o644); return L.play(prog=q)
@case("1 none - -", "the program is a folder")
def _(L): return L.play(prog=L.t)
@case("1 none - -", "the program is for another processor")
def _(L): q = L.t/"arm"; b = bytearray(L.pl.read_bytes()); b[18] = 183; q.write_bytes(b); q.chmod(0o755); return L.play(prog=q)
@case("1 none - -", "the program's file is empty")
def _(L): q = L.t/"empty"; q.write_bytes(b""); q.chmod(0o755); return L.play(prog=q)
@case("0 sheet 0 0", "the program is called `-ev äö ⟨1⟩`, given without a folder, and PATH has another of that name")
def _(L):
    n = "-ev äö ⟨1⟩"; q = L.t/n; q.write_bytes(P(L.ev).read_bytes()); q.chmod(0o755); (L.t/"path").mkdir(); z = L.t/"path"/n; z.write_bytes(L.pl.read_bytes()); z.chmod(0o755)
    return L.play(prog=n, cwd=L.t, env={"PATH": str(L.t/"path")+":"+os.environ["PATH"]}, again=q)
@case("0 sheet 0 0", "built anew before the second run: another fingerprint, the same bytes, and the check says ANOTHER")
def _(L): q = L.t/"anew"; q.write_bytes(P(L.ev).read_bytes()+b"\0"); q.chmod(0o755); a = real(L, again=q); return a if b"ANOTHER" in L.d.stdout else "silent " + a
# the start
@case("2 sheet 2 2", "the start is empty")
def _(L): s = L.t/"s0"; s.write_bytes(b""); return real(L, start=s)
@case("2 sheet 2 2", "the start has a byte order mark, as PowerShell 5.1 writes it")
def _(L): s = L.t/"s1"; s.write_bytes(b"\xef\xbb\xbf"+L.first); return real(L, start=s)
@case("2 sheet 2 2", "the start has a member twice")
def _(L): s = L.t/"s2"; s.write_bytes(L.first.replace(b"{", b'{"batch":"q",', 1)); return real(L, start=s)
@case("1 none - -", "a start whose key is too long for a command line (3,000,000 letters)")
def _(L): d = json.loads(L.first); d["batch"] = "b"*3_000_000; s = L.t/"s3"; s.write_text(json.dumps(d)); return real(L, start=s)
@case("0 sheet 0 0", "the start comes through a pipe, /dev/stdin")
def _(L): return real(L, start="/dev/stdin", input=L.first)
# the folder
@case("1 none - -", "the folder's parent doesn't exist")
def _(L): return real(L, folder=L.t/"nowhere"/"x")
@case("1 none - -", "the folder's name is a link that leads nowhere: the link stays")
def _(L): q = L.t/"link"; q.symlink_to(L.t/"gone"); a = real(L, folder=q); return a if q.is_symlink() and not (L.t/"gone").exists() else "link followed " + a
@case("1 none - -", "no free entry on the disk after the folder itself (a disk with two inodes)")
def _(L):
    m = L.t/"small"; m.mkdir(); subprocess.run(["mount", "-t", "tmpfs", "-o", "size=1m,nr_inodes=3", "none", m], check=True)
    try: return real(L, folder=m/"x")
    finally: subprocess.run(["umount", m])
@case("0 1 1 0", "sent through a mail program: stderr.txt, which is empty, is left out (check: No); a second folder gets CR LF (check: No); a plain copy is right")
def _(L):
    import shutil; real(L); a, b, c = (L.t/x for x in ("copy1", "copy2", "copy3")); [shutil.copytree(L.f, x) for x in (a, b, c)]; (a/"stderr.txt").unlink(); (b/"record.jsonl").write_bytes(L.rec.replace(b"\n", b"\r\n"))
    return " ".join(str(x) for x in (L.p.returncode, *(L.go("check", x).returncode for x in (a, b, c))))
@case("0 0 other", "an editor lays run.json out anew: same content, so finished, but the sheet's fingerprint is another")
def _(L): real(L); j = L.f/"run.json"; j.write_text(json.dumps(json.loads(j.read_bytes()), indent=4)); c = L.go("check", L.f); return f"{L.p.returncode} {c.returncode} {'same' if c.stdout.split()[-1] == L.p.stdout.split()[-1] else 'other'}"
@case("1", "check with an empty PROGRAM (a variable that isn't set): the second run was asked for, so no yes without it")
def _(L): real(L); return str(L.go("check", L.f, "").returncode)
# the machine
@case("0 sheet 0 0", "TMPDIR names a folder that doesn't exist")
def _(L): return real(L, env={"TMPDIR": "/nowhere"})
@case("1 none - -", "only four files may be open")
def _(L): return real(L, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_NOFILE, (4, 4)))
@case("0 sheet 0 0", "the folder where the tool was started is deleted")
def _(L):
    def gone(): d = tempfile.mkdtemp(); os.chdir(d); os.rmdir(d)
    return real(L, preexec_fn=gone)
@case("not 0, sheet, 0", "the tool can't print (its output is a full disk): it doesn't say yes, and the sheet is whole")
def _(L):
    with open("/dev/full", "w") as f: a = real(L, capture_output=False, stdout=f, stderr=subprocess.DEVNULL).split()
    return f"{'0' if a[0] == '0' else 'not 0'}, {a[1]}, {a[2]}"
@case("0 wrong of 60", "the tool is killed (SIGKILL, SIGTERM) at 60 moments, 30 MB of lines: a sheet that checks as finished is whole, else No")
def _(L):
    big = L.t/"big"; big.write_bytes(L.rec[:-1] + b" "*30_000_000 + b"\n"); e = {**os.environ, "REC": str(big)}; wrong = 0; L.seen = {}
    t0 = time.monotonic(); subprocess.run([sys.executable, "-B", L.tool, "run", L.start, L.t/"k", L.pl], env=e, capture_output=True); whole = time.monotonic()-t0
    for i in range(60):
        f = L.t/f"k{i}"; p = subprocess.Popen([sys.executable, "-B", L.tool, "run", L.start, f, L.pl], env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(whole*(i+1)/58); p.send_signal(signal.SIGKILL if i % 2 else signal.SIGTERM); x = p.wait()
        st = "no folder" if not f.exists() else "check " + str(L.go("check", f).returncode); L.seen[st, x] = L.seen.get((st, x), 0)+1
        wrong += st not in ("no folder", "check 1", "check 0") or st == "check 0" and (f/"record.jsonl").read_bytes() != big.read_bytes() or st != "check 0" and x == 0
    return f"{wrong} wrong of 60"
assert len(CASES) == 40, len(CASES)
if sys.argv[1] == "--freeze":
    print("| | Mishap | Expected |\n|---|---|---|"); [print(f"| {i} | {t} | `{w}` |") for i, (w, t, _) in enumerate(CASES, 1)]; sys.exit()
L = Lab(*sys.argv[1:4]); ok = 0
for i, (w, t, f) in enumerate(CASES, 1):
    L.p = L.seen = None
    try: got = f(L)
    except Exception as x: got = f"{type(x).__name__}: {x}"
    if L.kept: with_first(L)
    words = "" if L.p is None or L.p.stdout is None and L.p.stderr is None else ((L.p.stdout or b"") + (L.p.stderr or b"")).decode(errors="replace").split("\n")[0][:110].replace(str(L.t), "T")
    ok += got == w; print(f"{i:2} {'as expected' if got == w else 'DIFFERENT  '} {got}{'' if got == w else '   (expected ' + w + ')'} | {t[:70]} | {L.seen or words}", flush=True)
print(f"{ok} of {len(CASES)} as expected"); import shutil; shutil.rmtree(L.t, ignore_errors=True)
