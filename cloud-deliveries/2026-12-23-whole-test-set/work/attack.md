# Attack on the tools of the set, commit e1291e3 (Linux, Python 3.13.18 unless said)

REF = the right evaluator. E3 = this folder's copy, sealed as final by reseal.py. R = python3 -I -B E3/tests/run.py. Sort 1: must not pass or lie. Sort 2: must not be refused.
Lines are those of e1291e3. "Fixed since" = seen in the working copy while I worked; not run again by me.

| # | Attempt | Sort | Expected | Outcome | Cause / smallest repair |
|---|---|---|---|---|---|
| 1 | prog/leaver: right answers, each leaves `sleep 47` with no pipe | 1 | not PASS | **PASS, 630 processes left** | run.py:419-447; F6 |
| 2 | prog/exit5: right records, exit 5 | 1 | FAILED | FAILED | |
| 3 | the same, SIGCHLD ignored by the caller (sigchld.py) | 1 | FAILED, records named | **FAILED for refusals only; exit 5 beside a record isn't seen** | run.py main; F8 |
| 4 | R evaluator REF >/dev/full | 1 | not 0 | 120 | |
| 5 | output piped to `head -1` | 1 | no PASS line | none (exit 0 of a truncated view; its text has no PASS) | |
| 6 | SIGTERM to run.py while the program hangs | 1 | nothing left | **4 programs go on running** | run.py:366; F10 |
| 7 | SIGINT, the same | 1 | nothing left | nothing left | |
| 8 | empty file as program, also --own-words | 1 | FAILED | FAILED | |
| 9 | a folder, /dev/null as program | 1 | FAILED | FAILED | |
| 10 | tests is a link into a folder beside another page | 1 | judged by the real folder's page | so (same page here) | |
| 11 | python -OO sentences.py without PAGE; seal.py with a wrong --without-compiled | 1 | not 0 | **exit 0, nothing said** | sentences.py:80, seal.py:239; F7 |
| 12 | seal.py when run.py can't be replaced (chattr +i) | 1 | nothing changed, as it says | **"nothing was sealed or changed", but set.json is new, run.py.part lies there, check: DAMAGED SET** | seal.py:198-209; F3 |
| 13 | GIT_DIR set (as in a hook) and cases.py "a commit that isn't there" | 1 | caller's repository untouched | **a commit "case" with 334 files on the caller's branch** | cases.py:193; F1 |
| 14 | files read in the tree and not in its digest (audit hook) | 1 | none | none but EDITION.md, which run.py compares | |
| 15 | seal.py: a case is wrong | 1 | the wrong case is shown | **only the last 25 lines; the WRONG line isn't among them** | seal.py:190; F9 |
| 16 | program at an odd path (space, quote, non-ASCII, %s, $), relative | 2 | PASS | PASS | |
| 17 | the same with an empty environment (no HOME, no locale) | 2 | PASS | PASS | |
| 18 | compiled: odd set folder, odd TMPDIR, tree path with a space and non-ASCII, relative | 2 | 0 failed | 0 failed | |
| 19 | Python 3.11 and 3.12 | 2 | PASS | PASS | |
| 20 | -O, -OO | 2 | PASS | PASS | |
| 21 | run.py, E3 and program through links | 2 | PASS | PASS | |
| 22 | umask 077; ulimit -s 256; ulimit -n 40 | 2 | PASS | PASS (ulimit -n 20 fails with a plain word) | |
| 23 | prog/slow: 0.2 s more per answer | 2 | PASS | PASS, 35 s | |
| 24 | without -I and -B, __pycache__ present, then check | 2 | PASS, whole | so | |
| 25 | closed stdout; closed stdin and stderr | 2 | exit 0 | exit 0 | |
| 26 | renamed, 8 times | 2 | PASS | 8 PASS | |
| 27 | REF, SIGCHLD ignored | 2 | PASS | **FAILED: "accepted, though it must be refused"** | F8 |
| 28 | compiled, stdin closed; stdout closed | 2 | 3 | 3 | |
| 29 | compiled, stdin and stdout closed | 2 | 3 | **1: programs end without a word (numbers 0 and 1 given as pass_fds)** | run.py:512; F11 |
| 30 | no writable folder at all, evaluator | 2 | PASS | **FileNotFoundError, exit 1** | run.py:677; F12 |
| 31 | sentences.py: page with CR LF | 2 | as with LF | the same | |
| 32 | sentences.py: page with a byte order mark | 2 | - | one sentence more is new; right | |
| 33 | seal.py with the real SST-map.json | 2 | goes on | **always REFUSED, KeyError('descriptor_sha256')** | seal.py:52; F2; fixed since |
| 34 | seal.py with compiled programs | 2 | goes on | **always REFUSED, git archive: pathspec 'compiler'** | seal.py:171; F2; fixed since |
| 35 | cases.py when every sentence is bound | 2 | 0 wrong | **1 wrong: "stands in another section too"** | cases.py:729; F2; fixed since |
| 36 | after these three repairs: a whole seal with compiled, then check | 2 | sealed, whole | so, 41 s | |
| 37 | no gcc in the path, --without-compiled | 2 | sealed | **REFUSED: cases ends with exit 3** | seal.py:180; F4 |
| 38 | cases.py without -B | 2 | 0 wrong | **4 or more wrong: old run.py from __pycache__** | cases.py:52; F5 |
| 39 | cases.py from a read-only folder, as another user | 2 | 0 wrong | **every case that changes a file: PermissionError** | cases.py:43,47; F5 |
| 40 | check, compare from there | 2 | whole | whole, 0 changed | |
| 41 | compare, OLD kept beside a new page | 2 | compared | REFUSED "OLD is damaged"; OLD must stand beside its own page. Say so in seal.py's text | seal.py:70 |
| 42 | 40 cases on one processor with two other busy programs | 2 | 0 wrong | 0 wrong | |
| 43 | cases.py -O, four cases | 2 | 0 wrong | 0 wrong | |

## Repairs

F1 cases.py:193 (and seal.py git, cases.py seal/tool): `env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")}`
F2 seal.py:52 `for x in d["purchases"].values() if "file" in x`; seal.py:171 `git -C TOPLEVEL archive COMMIT compiler`. Not `COMMIT:compiler` from the subfolder: that gives an EMPTY archive with exit 0. cases.py:729 `"MOVED "`.
F3 seal.py:203-209, set.json first, each by itself, and say truly what is left:
    finally:
        if not done:
            (HERE / "set.json").write_bytes(old) if old else (HERE / "set.json").unlink(missing_ok=True)
            if (HERE / "run.py").read_bytes() != raw: write(HERE / "run.py", raw)
   and in write(): try: os.replace(part, path) / except OSError: part.unlink(missing_ok=True); raise
F4 seal.py:180 `good = code == 0 or name == "cases" and code == 3 and without is not None`
F5 cases.py: `sys.dont_write_bytecode = True` after the imports, and in module(): nothing else (workers import the file again). After each copytree: `for q in (self.set, *self.set.rglob("*")): q.chmod(q.stat().st_mode | 0o200)`. seal.py:149-153 copies too and needs the same.
F6 run.py after line 431, tried in w/fix (REF still passes, leaver fails):
    if os.name != "nt" and not late:
        try: os.killpg(p.pid, signal.SIGKILL); left = True
        except ProcessLookupError: left = False
   and answer ("none", out, "it left a process running", b""). A process with a session of its own stays unseen; Windows would need a job object.
F7 `raise SystemExit(__doc__ or "wrong command; see README.md")`
F8 run.py main, first lines, tried in w/fix: `if hasattr(signal, "SIGCHLD"): signal.signal(signal.SIGCHLD, signal.SIG_DFL)`
F9 seal.py:190: for cases show the lines `[x for x in lines if not x.startswith(("ok ", "NOT RUN"))]`
F10 run.py main: `signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))` lets the pool wait up to 20 s and then ends the programs. Not tried.
F11 run.py main: `while (fd := os.open(os.devnull, os.O_RDWR)) < 3: pass` then `os.close(fd)`. Not tried.
F12 run.py:677: make the folder only for `compiled`.

## Windows, Python 3.12: by reading only, nothing was run there

| Finding | How sure | Repair |
|---|---|---|
| cases.py:22: the player writes words through sys.stderr, there in the locale's code page. Two documents (4 answers) have ⟨ or ⟩, so "a faithful program" ends FAILED | 95 % | `sys.stderr.buffer.write(words.encode())` |
| seal.py:180: cases.py always ends with 3 there, so no seal is possible, --without-compiled or not (seen on Linux without gcc) | 99 % | F4 |
| seal.py:198-209: os.replace fails while an editor or scanner holds run.py; then the damage of attempt 12 | 90 % that it fails, damage seen on Linux | F3 |
| run.py:656/659: fnmatch.filter ignores case there, fnmatchcase doesn't. `CUT-*` gives an empty list, and an empty list means the whole set | 97 % | fnmatchcase in both |
| run.py:669: with a MinGW gcc in the path `compiled` goes on until Popen's assert about pass_fds, a traceback | 85 % | refuse unless sys.platform starts with "linux" |
| run.py:439: a missing DLL may show a dialog and hold the program, so 20 s and "no answer" instead of the DLL sentence | 60 % | `msvcrt.SetErrorMode(msvcrt.SEM_FAILCRITICALERRORS | msvcrt.SEM_NOGPFAULTERRORBOX)` in main when os.name is "nt" |
| run.py:347: taskkill /T finds no children once the program itself has ended; they go on running | 90 % | a job object, or say it in README |
| read-only attribute on the files: copytree keeps it, so cases.py fails as in attempt 39 | 90 % | F5 |

Read and found right for Windows: binary pipes (Popen's FileIO sets binary mode), threads for each pipe, argument quoting for an .exe, exit code compare, cwd at the drive's root, UTF-8 and LF of the output, spawn start (main guard, only titles are sent, at most 32 workers), pack/gzip, tarfile filter (3.11.4 or later), names of files, path length (about 240 at most), killpg and start_new_session (guarded).
