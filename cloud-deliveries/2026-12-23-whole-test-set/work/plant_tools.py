"""plant_tools.py: takes each repair of the tools out again, alone, in a copy, and runs the case that is there for it. The case must come out WRONG.
usage: plant_tools.py REPOSITORY [NUMBER...]      Exit 0: every planted fault was noticed. With the unchanged tools cases.py has no wrong case."""
import concurrent.futures as cf, os, shutil, signal, subprocess, sys, tempfile
from pathlib import Path
SET = Path(__file__).resolve().parent.parent / "set"
R, S, N = "run.py", "seal.py", "sentences.py"
FAULTS = [   # (title, file, old text, new text, words of a case's title)
 ("1a ready: what third.patch proposes, two bytes", R, 'if said_so != b"R":', 'if len(said_so) != 2:', "gives back all that it took"),
 ("1b ready: one byte is enough, the end of the pipe isn't awaited", R, "while len(said_so) < 2 and", "while len(said_so) < 1 and", "sends its byte and never ends that pipe"),
 ("1c ready: the byte isn't looked at", R, 'if said_so != b"R":', "if not said_so:", "sends another byte"),
 ("1d ready: the clock isn't asked", R, "t.join(max(0, clock - time.monotonic()))", "t.join()", "never says that it is ready"),
 ("2 compare: OLD isn't checked", S, "suites.append(run.load(folder, seal))", "suites.append(run.load(new, run.LINE.search((new / 'run.py').read_bytes())[1].decode())); suites[-1]['expected'] = rows(folder, 'expected.jsonl')", "OLD was damaged so that"),
 ("3a the descriptor is looked for anywhere on the page", S, "elif found[0].decode(\"utf-8\", \"replace\") != due:", "elif due.encode() not in files['EDITION.md']:", "right digest stands elsewhere"),
 ("3b the descriptor is looked for anywhere in checks.json", S, "if not given or set(given) != {due}:", "if due.encode() not in files[name]:", "but not in its member"),
 ("3c the page may bind twice", S, "if len(found) != 1 or len(ANY.findall(files[\"EDITION.md\"])) != 1:", "if not found:", "binds the descriptor twice"),
 ("4a interned: the word anywhere", R, "need(not may or not flagged(line),", "need(not may,", "a faithful program"),
 ("4b interned: not looked for", R, "need(not may or not flagged(line),", "need(True,", "interned in a publication"),
 ("4c interned: only where third.patch looks", R, "need(not may or not flagged(line),", "need(not any('interned' in f or 'interned' in f.get('publication', {}) for f in line.get('fragments', ())),", "where it never stood"),
 ("4d interned: names of choices count as members", R, 'k in ("choices", "head_coverage") and not user', "False", "interned as the name of a choice"),
 ("5 output beyond the limit is cut and not named", R, "over.set()", "pass", "a program that writes without end"),
 ("6 a second program that keeps the output isn't stopped nor left behind", R, "        t.join(max(0, clock - time.monotonic()))\n", "        t.join()\n", "keeps its output"),
 ("7 a program that goes on running after its output has ended", R, "p.wait(max(0.01, clock - time.monotonic()))", "p.wait()", "ends its output and goes on running"),
 ("8 every question is asked, though none is answered", R, "if len(late) >= LATE:", "if False:", "isn't asked to the end"),
 ("9 an empty line on standard error passes (judge)", R, "        if message:\n            return \"a record, but", "        if message.strip():\n            return \"a record, but", "empty line on standard error"),
 ("10 a refusal of white space only", R, "if not message.strip():", "if not message:", "only white space"),
 ("11 records of the two observers exchanged", R, 'need((line["batch"], line["start"], line["observer"]) == (start["batch"], start["start"], observer),', "need(True,", "two observers are exchanged"),
 ("12 a record that breaks off", R, 'need(records[key].endswith(b"\\n"),', "need(True,", "without its last line feed"),
 ("13 a member twice", R, "if len(d) != len(pairs):", "if False:", "a member twice"),
 ("14 a damaged row ends in a traceback, exit 1", R, "except (KeyError, TypeError, ValueError, AttributeError, IndexError, RecursionError, OSError) as e:", "except ZeroDivisionError as e:", "a row without its document"),
 ("15 packed records bound by their packing", R, "need(sha(files[name]) == digest, name,", "need(sha(files[name]) == digest and (name != 'records.jsonl' or packed == pack(files[name])), name,", "packed by another program"),
 ("16 Python's own gzip header", R, 'return b"\\x1f\\x8b\\x08\\x00\\x00\\x00\\x00\\x00\\x02\\xff" + z', 'return b"\\x1f\\x8b\\x08\\x00\\x00\\x00\\x00\\x00\\x02\\x03" + z', "packing"),
 ("17 a file too many in the folder", R, 'need(not extra, "not in the list:"', 'need(True, "not in the list:"', "file too many in the folder"),
 ("18 the tools aren't looked at", R, "need(sha(LINE.sub(b'SEAL = \"\"', read(here / name))) == digest, name,", "need(True, name,", "a cut off README"),
 ("19 names that differ in capitals only", R, "need(len({n.lower() for n in names}) == len(names),", "need(True,", "Windows takes for one"),
 ("20 a trial may pass", R, 'or suite["top"]["trial"] or ran', "or ran", "the seal is a trial"),
 ("21 a star asks for nothing and the rest isn't named", R, "names = [n for n in every if any(fnmatch.fnmatchcase(n, m) for m in names)]", "names = every", "with a star"),
 ("22 a final seal with open points", S, "    if not trial:\n", "    if False:\n", "while points are open"),
 ("23 a sentence that moved counts as bound", N, '"changed", "moved", "no test"', '"changed", "no test"', "another section"),
 ("25 seal.py follows GIT_DIR", S, "stdin=subprocess.DEVNULL, env=NO_GIT)", "stdin=subprocess.DEVNULL)", "inside a hook"),
 ("26 set.json isn't put back", S, "if not done and (folder", "if False and (folder", "can't be written"),
 ("27 a wrong command of seal.py ends with exit 0", S, 'raise SystemExit(__doc__ or "wrong command; see README.md")\n\n\nif __name__', 'raise SystemExit(__doc__)\n\n\nif __name__', "seal.py: a wrong command"),
 ("28 a wrong command of sentences.py ends with exit 0", N, 'raise SystemExit(__doc__ or "wrong command; see README.md")', "raise SystemExit(__doc__)", "sentences.py: a wrong command"),
 ("29 what a program leaves running goes on", R, 'if not late and os.name != "nt":', "if False:", "leaves another one running"),
 ("30 the runner ends and leaves a hanging program", R, "    signal.signal(signal.SIGTERM, end)\n", "", "is told to end"),
 ("31 ends of children that the caller ignores", R, "signal.signal(signal.SIGCHLD, signal.SIG_DFL)", "pass", "ignores the ends"),
 ("24 the live pipe is read outside the clock", R, "(live, got[2])) if fd is not None]", ") if fd is not None] ; live is not None and take(live, got[2])", "keeps the live pipe"),
]


def one(f):
    title, name, old, new, words = f
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "compiler/m2/editions/E3/tests"
        shutil.copytree(SET, copy, ignore=shutil.ignore_patterns("__pycache__"))
        for n in ("EDITION.md", "descriptor.json", "checks.json", "byte-cases.json", "SST-map.json"):
            shutil.copy(Path(sys.argv[1]) / "compiler/m2/editions/E3" / n, copy.parent / n)
        t = (copy / name).read_bytes().decode()
        if t.count(old) != 1:
            return title, "NOT PLANTED: the old text stands %d times" % t.count(old), False
        (copy / name).write_bytes(t.replace(old, new).encode())
        try:
            p = subprocess.Popen([sys.executable, "-I", "-B", "cases.py", words], cwd=copy, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, start_new_session=True)
            out, err = p.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)                  # with all that the case started
            p.wait()
            return title, "the case hangs: noticed", True
        said = out.decode("utf-8", "replace")
        wrong = [x[7:] for x in said.split("\n") if x.startswith("WRONG")]
        return title, "; ".join(wrong) or "MISSED: " + said[-200:] + err.decode()[-300:], bool(wrong)


if __name__ == "__main__":
    faults = [f for f in FAULTS if (len(sys.argv) < 3 or f[0].split()[0] in sys.argv[2:])]
    with cf.ThreadPoolExecutor(6) as pool:
        done = list(pool.map(one, faults))
    for title, said, ok in done:
        print("%-8s %s\n         %s" % ("noticed" if ok else "MISSED", title, said))
    print("%d faults, %d noticed" % (len(done), sum(ok for *_, ok in done)))
    sys.exit(not all(ok for *_, ok in done))
