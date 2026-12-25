#!/usr/bin/env python3
"""faults.py TREE NEW_FOLDER EVALUATOR    the 28 faults of behind-list, 22 and 27 at their new place, and eight for step 45. Each goes into a copy of its own, and a kept test must complain. First the clean tree."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R, C, N, L = "compiler/m2/runtime/", "compiler/m2/integration/child.c", "compiler/run-note.py", "compiler/linux-compile.py"
FAULTS = [
    ("1 the program ends with 0 for a whole note", C, "return 5;", "return 0;"),
    ("2 the missing amount is that of the other allowance", R+"a1_note.h", "e->state==WORK?e->deficit.w:e->deficit.c", "e->state==WORK?e->deficit.c:e->deficit.w"),
    ("3 the price is right, the count of steps lacks one", R+"a1_note.h", "(unsigned long long)r->prefix", "(unsigned long long)r->prefix-1"),
    ("4 every place is told as visit 1", R+"a1_note.h", "r->end.visit=r->im->visits[e->i]", "r->end.visit=1"),
    ("5 the line of a let still goes out", R+"a1_case.h", "    A1_NO_LINE(true);\n", ""),
    ("6 the line of a search among rules still goes out", R+"a1_rules.h", "    A1_NO_LINE(true);\n", ""),
    ("7 a program is made without its list though nobody asked", L, 'compiler="gcc", note=False', 'compiler="gcc", note=True'),
    ("8 the note names a limit one too high", N, '"%d\\n" % room', '"%d\\n" % (room + 1)'),
    ("9 only the first 4,000 bytes of the program's words are read, as linux-compile.py does", N, "ending(said, p.returncode)", "ending(said[:4000], p.returncode)"),
    ("10 a line of the record that comes in two parts loses the first", N, "left += new\n", "left = new\n"),
    ("11 the rest of construction is counted from the work; run and check share the mistake", N, 'grant["C"] - c, grant["W"]', 'grant["W"] - c, grant["W"]'),
    ("12 an unknown amount is told as 0", R+"a1_note.h", "r->end.certified=e->certified;", ""),
    ("13 the started program has no bound on storage", L, "    storage(); LIBC.prctl", "    LIBC.prctl"),
    ("14 when the command is ended, its program goes on alone", L, "storage(); LIBC.prctl(1, signal.SIGKILL) ", "storage() "),
    ("15 a limit of the program is told as a stop that the start orders", R+"a1_note.h", "e->cause==r->o->stop_cause", "e->cause!=0"),
    ("16 a pair is answered without its quotes", R+"a1_records.c", "    if (b && b->kind!=A1_NATURAL) { P(\"\\\"\"); append(&r->answer,\"\\\"\",1); }\n", ""),
    ("17 an ended check leaves a broken-off list under its name", N, '    with tempfile.NamedTemporaryFile("wb", buffering=0', '    with open(path, "xb", buffering=0) as f: yield f; return\n    with tempfile.NamedTemporaryFile("wb", buffering=0'),
    ("18 what was begun isn't cleared away when the command is ended", N, "        finally: pathlib.Path(f.name).unlink(missing_ok=True)", "        except OSError: raise"),
    ("19 an interruption from the keyboard or a closed window isn't an ordinary end", N, "(signal.SIGTERM, signal.SIGINT, signal.SIGHUP):", "(signal.SIGTERM,):"),
    ("20 a disk without second names loses the note", N, "                os.rename(f.name, path)\n", "                raise\n"),
    ("21 the note can't be written, and nobody is shown it", N, "    try: print(note, end=\"\", flush=True)", "    try: lost or print(note, end=\"\", flush=True)"),
    ("22 a screen that can't show a sign ends the command", L, "f.reconfigure(errors=\"backslashreplace\")", "f"),
    ("23 the compiler's own files go into the common folder", L, ', "TMPDIR": str(folder)}', "}"),
    ("24 the clock on the wall decides whether time is over", L, "cut, stop = 0, None, False, time.monotonic() + seconds", "cut, stop = 0, None, False, time.time() + seconds"),
    ("25 a name is put into quotation marks by hand and read by a shell", L, "subprocess.run([compiler, *FLAGS,", "subprocess.run('\"%s\" \"$@\"' % compiler and [\"sh\", \"-c\", compiler + ' \"$@\"', \"sh\", *FLAGS,"),
    ("27 a closed output ends the command with 1, which means that the note is wrong", L, "in filter(None, (sys.stdout, sys.stderr)):", "in (sys.stdout, sys.stderr):"),
    ("28 a disk without rights loses the note", N, "with contextlib.suppress(OSError): os.fchmod", "os.fchmod"),
    ("26 linux-compile.py's programs go on alone", L, "preexec_fn=lambda: bounds(here))", "preexec_fn=storage)"),
    ("29 the digest of a file needs Python 3.11", N, "    h = hashlib.sha256()                                                  #", "    with open(path, 'rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()\n    h = hashlib.sha256()  #"),
    ("30 a lost word on standard error changes the exit", N, "    except OSError: os.dup2(os.open(os.devnull, os.O_WRONLY), 2)", "    except ZeroDivisionError: pass"),
    ("31 a start that Python can't read makes the note wrong", N, "    except Exception as e: ", "    except (OSError, ValueError, KeyError, TypeError) as e: "),
    ("32 a pipe gets the number of a closed output", L, "        except OSError: os.set_inheritable(os.open(os.devnull, os.O_RDWR), True)", "        except OSError: pass"),
    ("33 a time that Python can't wait is taken", N, "o.seconds <= 2e6", "o.seconds < 1e9"),
    ("34 a list has more rights than the user gives", N, "0o666 & ~mask", "0o644"),
    ("35 nobody says that the screen lacks a sign", N, "        except UnicodeEncodeError: tell(", "        except UnicodeEncodeError: str("),
    ("36 with the error output closed its words go to the output", N, "try: sys.stderr and print(", "try: print("),
]
tree, out, evaluator = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), os.path.abspath(sys.argv[3]); out.mkdir()
def one(k):
    name, file, a, b = FAULTS[k] if k is not None else ("0 the clean tree", None, "", ""); t = out / str(0 if k is None else k + 1)
    for part in ("compiler", "docs/start"): shutil.copytree(tree / part, t / part, copy_function=os.link)      # hard links: the changed file is made anew
    if file:
        f = t / file; text = f.read_text(); assert text.count(a) == 1, (name, text.count(a)); f.unlink(); f.write_text(text.replace(a, b))
    whole, seen = 0, []
    for test, more in (("run_note_test.py", [str(t) + "-out", "--evaluator", evaluator]), ("linux_compile_test.py", [])):          # the second with its made-up children only, two seconds
        p = subprocess.run([sys.executable, "compiler/" + test, *more], cwd=t, capture_output=True, text=True, timeout=300); whole |= p.returncode
        if p.returncode: seen += [l[5:].split(" | ")[0] for l in p.stdout.split("\n") if l.startswith("FAIL")] or p.stderr.strip().split("\n")[-1:]
    return name, whole, seen
with ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, [None, *([int(x) - 1 for x in sys.argv[4:]] or range(len(FAULTS)))]))
for name, x, why in rows: print(name, "|", "passes" if not x else "SEEN by %d: %s" % (len(why), "; ".join(why[:3])))
bad = [r[0] for r in rows[1:] if not r[1]] + [r[0] for r in rows[:1] if r[1]]; print("NOT AS DUE: " + "; ".join(bad) if bad else "all seen, the clean tree passes"); sys.exit(bool(bad))
