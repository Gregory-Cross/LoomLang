"""Seals the set for one commit of the page: checks everything first, then writes set.json and its digest into run.py.

  python3 -I -B seal.py final COMMIT PROGRAM "why" [--without-compiled "reason"]      the seal of a freeze
  python3 -I -B seal.py trial COMMIT PROGRAM "why" [--without-compiled "reason"]      the same, but open points may remain; no run of a trial can pass
  python3 -I -B seal.py compare OLD                                                   what differs from OLD; writes nothing. For the second person

COMMIT: a commit of the repository in which this folder lies. EDITION.md, descriptor.json, checks.json, SST-map.json and byte-cases.json are taken from
it, never from the folder. PROGRAM: the reference evaluator, built from the same commit. OLD: this folder as it was sealed before.

Checked, all of it each time: the folder and every row (run.py, load); that each digest of the descriptor stands in its place, on the page and in
the three lists; that sentences.jsonl fits the page; open.json; PROGRAM against every answer and its very words, plain and renamed; the compiled programs of that commit,
plain and renamed (Linux with gcc); the runner's own tests (cases.py). The checks run on a copy. If one fails, nothing is written.
What no command checks: whether the expected answers are right. Whoever seals answers for the change, and a second person reads it (README)."""
import collections, concurrent.futures as cf, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))                                 # -I leaves it out; what Python itself has is loaded already
import run, sentences

E3 = "compiler/m2/editions/E3/"
PLACE = re.compile(rb"(?m)^(?:PROPOSED|DECIDED) \xc2\xb7 Use descriptor\.json exactly as supplied, SHA-256 `([^`]*)`\.")
ANY = re.compile(rb"Use descriptor\.json exactly as supplied")


MINUTES = 20                                                  # for one check; together they take about two


class Refused(Exception):
    pass


NO_GIT = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}      # inside a hook GIT_DIR names another repository


def git(*argv, where=HERE):
    p = subprocess.run(["git", "-C", str(where), *argv], capture_output=True, stdin=subprocess.DEVNULL, env=NO_GIT)
    if p.returncode:
        raise Refused("git %s: %s" % (argv[0], p.stderr.decode("utf-8", "replace").strip()[:300]))
    return p.stdout


def rows(folder, name):
    return [json.loads(line) for line in (folder / name).read_bytes().decode("utf-8").split("\n") if line]


def places(files):
    """What is wrong with the digests of the descriptor: each must stand in its own place. Elsewhere in a file it proves nothing."""
    due, wrong = run.sha(files["descriptor.json"]), []
    found = PLACE.findall(files["EDITION.md"].replace(b"\r\n", b"\n"))
    if len(found) != 1 or len(ANY.findall(files["EDITION.md"])) != 1:
        wrong.append("EDITION.md must have the sentence that binds descriptor.json once, and has it %d times" % len(found))
    elif found[0].decode("utf-8", "replace") != due:
        wrong.append("EDITION.md binds another descriptor.json: %s instead of %s" % (found[0].decode("utf-8", "replace"), due))
    for name in ("checks.json", "byte-cases.json", "SST-map.json"):
        try:
            d = run.strict(files[name].decode("utf-8"))
            given = [d["descriptor_sha256"]] if name != "SST-map.json" else [x.get("descriptor_sha256", "nothing") for x in d["purchases"].values() if "file" in x or "descriptor_sha256" in x]      # those without a file are starts of older editions
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            given = ["nothing (%r)" % e]
        if not given or set(given) != {due}:
            wrong.append("%s names another descriptor.json in descriptor_sha256: %s" % (name, ", ".join(sorted(set(map(str, given)) - {due})) or "nothing"))
    return wrong


def compare(old, new):
    """Names what two folders have differently: programs, documents, answers, sentences and their tests. Both must be whole first."""
    suites = []
    for folder, word in ((old, "OLD"), (new, "this folder")):
        try:
            seal = run.LINE.search((folder / "run.py").read_bytes())[1].decode()
            suites.append(run.load(folder, seal))
        except (OSError, TypeError) as e:
            raise Refused("%s isn't a sealed set: %s" % (word, e))
        except run.Damaged as e:
            raise Refused("%s is damaged, so nothing is compared: %s" % (word, e))
        print("%s: sealed %s%s" % (word, seal, ", a trial" if suites[-1]["top"]["trial"] else ""))
    was, now = suites
    def show(what, names):
        names = sorted(names)
        print("%s: %d %s" % (what, len(names), " ".join(names)))
    a, b = ({**s["top"]["edition"], **s["top"]["files"], **s["top"]["tools"]} for s in suites)
    show("files changed", [n for n in a.keys() | b.keys() if a.get(n) != b.get(n)])
    was_, now_ = ({r["name"]: r for r in s["expected"]} for s in suites)
    show("documents added", now_.keys() - was_.keys())
    show("documents removed", was_.keys() - now_.keys())
    both = [n for n in now_ if n in was_]
    show("documents changed", [n for n in both if now_[n]["document"] != was_[n]["document"]])
    show("answers changed", [n for n in both if now_[n]["answers"] != was_[n]["answers"]])
    kinds = {n: [" and ".join(sorted({e["ending"] for e in r[n]["answers"].values()})) for r in (was_, now_)] for n in both}
    show("of these another ending", ["%s (%s -> %s)" % (n, *k) for n, k in kinds.items() if k[0] != k[1]])
    show("another word on who made or checked it", [n for n in both if any(now_[n][k] != was_[n][k] for k in ("source", "checked"))])
    was_, now_ = ({(r["section"], r["words"]): r for r in s["sentences"]} for s in suites)
    why = lambda r: " ".join(r.get("tests", ())) or str(r.get("why"))
    for mark, one, other in (("- ", was_, now_), ("+ ", now_, was_)):
        for key in one:
            if key not in other:
                print("%s%s: %s\n      %s" % (mark, *key, why(one[key])))
    for key in now_:
        if key in was_ and now_[key] != was_[key]:
            print("re-pointed %s: %s\n      %s -> %s" % (*key, why(was_[key]), why(now_[key])))


def beside(old, new):
    """What changed on the page that no row of sentences.jsonl can show."""
    pages = [raw.decode("utf-8").replace("\r\n", "\n") for raw in (old, new)]
    a, b = ([key for key in sentences.sentences(p)] for p in pages)
    both = set(a) & set(b)
    looks = {"the headings": lambda p: [x for x in p.split("\n") if x.startswith("#") or x.strip() in sentences.HEADS], "the targets of links": lambda p: re.findall(r"\]\([^)]*\)", p)}
    return [what for what, f in looks.items() if f(pages[0]) != f(pages[1])] + ["the order of the sentences, or how often one stands there"] * ([x for x in a if x in both] != [x for x in b if x in both])


def other_words(said):
    """Does a run say that refusals came in other words? In a run where all is right this is its first line."""
    return bool(re.search(r"(?m)^OTHER WORDS: ", said))


def told(argv, cwd):
    """(exit, everything it printed) of one of our own programs."""
    more = {} if os.name == "nt" else dict(start_new_session=True)
    p = subprocess.Popen([sys.executable, "-I", "-B", *map(str, argv)], cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **more)
    try:
        said = p.communicate(timeout=MINUTES * 60)[0].decode("utf-8", "replace")
        return p.returncode, said
    except BaseException as e:                                # also when somebody interrupts the sealing: nothing goes on running
        run.stop(p)
        if isinstance(e, subprocess.TimeoutExpired):
            raise Refused("%s didn't end in %d minutes" % (Path(argv[0]).name, MINUTES))
        raise


def snapshot():
    return {p.relative_to(HERE).as_posix(): run.sha(p.read_bytes()) for p in HERE.rglob("*") if p.is_file() and "__pycache__" not in p.parts}


def seal(trial, commit, program, why, without):
    if not why.strip():
        raise Refused("say why the set changes")
    commit = git("rev-parse", "--verify", "--end-of-options", commit + "^{commit}").decode().strip()
    files = {n: git("cat-file", "blob", "%s:%s%s" % (commit, E3, n)) for n in ("EDITION.md", "descriptor.json", "checks.json", "byte-cases.json", "SST-map.json")}
    began = snapshot()
    raw = (HERE / "run.py").read_bytes()
    if len(run.LINE.findall(raw)) != 1:
        raise Refused("run.py must have one line SEAL")
    named, old = run.LINE.search(raw)[1].decode(), (HERE / "set.json").read_bytes() if (HERE / "set.json").exists() else b""
    try:
        before = json.loads(old or b"{}")
    except ValueError:
        before = {}
    wrong = places(files)
    for n in ("EDITION.md", "descriptor.json"):
        if (HERE.parent / n).exists() and (HERE.parent / n).read_bytes() != files[n]:
            wrong.append("%s one folder up isn't the one of commit %s" % (n, commit[:12]))
    open_points = run.strict((HERE / "open.json").read_bytes().decode("utf-8"))
    if type(open_points) is not list or not all(type(x) is str and x.strip() for x in open_points):
        raise Refused("open.json must be a list of points in words")
    if without:
        open_points = [*open_points, "compiled programs weren't run: " + without]
    if without == "":
        raise Refused("say why compiled programs aren't run")
    if not trial:
        wrong += ["open: " + x for x in run.strict((HERE / "open.json").read_bytes().decode("utf-8"))]
    program = Path(program).resolve()
    if not program.is_file():
        raise Refused("there is no program %s" % program)
    expected = rows(HERE, "expected.jsonl")
    top = dict(why=why + ("" if without is None else " (compiled programs NOT RUN: %s)" % without), before=named, trial=trial, page_commit=commit, edition={n: run.sha(files[n]) for n in ("EDITION.md", "descriptor.json")},
               documents=len(expected), endings=dict(sorted(collections.Counter(e["ending"] for r in expected for e in r["answers"].values()).items())),
               files={n: run.sha(run.gzip.decompress((HERE / "records.jsonl.gz").read_bytes()) if n == "records.jsonl" else (HERE / n).read_bytes()) for n in run.DATA},
               tools={n: run.sha(run.LINE.sub(b'SEAL = ""', (HERE / n).read_bytes())) for n in run.TOOLS})
    set_json = (json.dumps(top, indent=1, ensure_ascii=False) + "\n").encode()
    run_py = run.LINE.sub(b'SEAL = "%s"' % run.sha(set_json).encode(), raw)

    with tempfile.TemporaryDirectory() as folder:
        place = Path(folder) / "E3"
        copy = place / "tests"
        shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("__pycache__"))
        writable(copy)
        for n in files:
            (place / n).write_bytes(files[n])
        (copy / "set.json").write_bytes(set_json)
        (copy / "run.py").write_bytes(run_py)
        try:
            suite = run.load(copy, run.sha(set_json))
        except run.Damaged as e:
            raise Refused("\n".join([*wrong, str(e)]))
        for name in ("expected.jsonl", "sentences.jsonl"):
            if (HERE / name).read_bytes() != b"".join((json.dumps(r, ensure_ascii=False) + "\n").encode() for r in rows(HERE, name)):
                wrong.append("%s isn't written as this program writes it" % name)
        keys = collections.Counter((r["section"], r["words"]) for r in suite["sentences"])
        wrong += ["two rows for one sentence in sentences.jsonl: %s: %s" % k for k, n in keys.items() if n > 1]
        wrong += ["a sentence has both tests and a reason why it has none, or neither: %s: %s" % (r["section"], r["words"]) for r in suite["sentences"] if bool(r.get("tests") or r.get("written")) == ("why" in r)]
        jobs = {"sentences": [copy / "sentences.py", place / "EDITION.md"], "cases": [copy / "cases.py"]}
        digest = run.digest("evaluator", program)
        for word in ("", "renamed"):
            jobs["evaluator " + word] = [copy / "run.py", "evaluator", program, digest, *word.split()]
        if without is None and not wrong:
            tree = Path(folder) / "tree"
            tree.mkdir()
            with tarfile.open(fileobj=io.BytesIO(git("archive", commit, "compiler", where=git("rev-parse", "--show-toplevel").decode("utf-8").rstrip("\r\n")))) as t:
                t.extractall(tree, filter="data")
            for word in ("", "renamed"):
                jobs["compiled " + word] = [copy / "run.py", "compiled", tree, run.digest("compiled", tree), *word.split()]
        if wrong:                                             # the long checks only for a set that may still be sealed
            jobs = {"sentences": jobs["sentences"]}
        with cf.ThreadPoolExecutor(2) as pool:
            answers = dict(zip(jobs, pool.map(lambda argv: told(argv, folder), jobs.values())))
        for name, (code, said) in answers.items():
            ends = dict(sentences=r"[1-9]\d* different sentences: .*; 0 bound sentences are gone", cases=r"[1-9]\d* cases, 0 wrong, \d+ not run").get(name, r"NOT A PASS: .*" if trial or name.startswith("compiled") else "PASS, renamed" if "renamed" in name else "PASS")
            whole = re.fullmatch(ends, said.strip().split("\n")[-1])      # exit 0 alone may mean that it ran nothing
            good = code == 0 or name == "cases" and code == 3 and without is not None      # 3: this system can't run those for compiled programs
            if name.startswith(("evaluator", "compiled")):    # a trial, a script and compiled programs end with 3; only these reasons are allowed
                reasons = {x for x in said.split("\n") if x.startswith("NOT BOUND")}
                fine = {"NOT BOUND: the seal is a trial"} if trial else set()
                if name.startswith("compiled"):
                    reasons = {x for x in reasons if not x.startswith("NOT BOUND: built with ")}
                    good = code == 3 and reasons <= fine
                else:
                    good = code == (3 if trial else 0) and reasons == fine and "\nNOT RUN" not in said
            if name == "cases":
                said = "\n".join(x for x in said.split("\n") if not x.startswith("ok "))
            if name.startswith("evaluator") and other_words(said):      # another evaluator may use its own, but what is sealed as main's words must be them
                good = False
            if not good or not whole:
                wrong.append("%s ends with exit %d:\n    %s" % (name.strip(), code, "\n    ".join(said.strip().split("\n")[-25 if name != "sentences" else 0:])))
            else:
                print("checked: %-20s %s" % (name, next((x for x in reversed(said.strip().split("\n")) if re.search(r"documents in the set|\d cases|different sentences", x)), "")))
    if wrong:
        raise Refused("\n".join(wrong))
    if snapshot() != began:
        raise Refused("the folder was changed while it was checked")

    put(HERE, set_json, run_py)
    run.load(HERE, run.sha(set_json))
    for part in ("edition", "files", "tools"):
        for n in sorted(top[part].keys() | before.get(part, {}).keys()):
            if top[part].get(n) != before.get(part, {}).get(n):
                print("changed:", n)
    if before.get("edition", {}).get("EDITION.md") not in (None, top["edition"]["EDITION.md"]) and before.get("files", {}).get("sentences.jsonl") == top["files"]["sentences.jsonl"]:
        print("CAREFUL: the page changed and no sentence did. Order, white space, a link, a heading or a sentence that stands twice: read its difference")
    try:
        quiet = beside(git("cat-file", "blob", "%s:%sEDITION.md" % (before["page_commit"], E3)), files["EDITION.md"])
    except (Refused, KeyError):
        quiet = ["nobody knows what, since the page of the seal before isn't here"]
    if quiet:
        print("CAREFUL: beside its sentences the page changed in: %s. Read its difference" % "; ".join(quiet))
    print("documents", before.get("documents"), "->", top["documents"])
    for x in open_points:
        print("OPEN:", x)
    print("page of commit", commit)
    print("evaluator", digest)
    print("before", named)
    print("sealed", run.sha(set_json), "AS A TRIAL: no run of it can pass" if trial else "")
    print("SHA-256 of run.py, for the second person and the record of a freeze:", run.sha(run_py))


def writable(folder):
    """A copy of a folder that may only be read must still be a folder to work in."""
    for p in (folder, *folder.rglob("*")):
        p.chmod(p.stat().st_mode | 0o700 if p.is_dir() else p.stat().st_mode | 0o600)


def write(path, raw):
    """All of the file or nothing."""
    part = path.with_name(path.name + ".part")
    try:
        part.write_bytes(raw)
        os.replace(part, path)
    finally:
        if part.is_file():
            part.unlink()


def put(folder, set_json, run_py):
    """Both files or neither, also after an interruption: they must fit each other."""
    path = folder / "set.json"
    old, done = path.read_bytes() if path.exists() else None, False
    try:
        write(path, set_json)
        write(folder / "run.py", run_py)
        done = True
    finally:
        if not done and (folder / "run.py").read_bytes() != run_py:
            if old is None:
                path.unlink(missing_ok=True)
            else:
                write(path, old)


def main(argv):
    without = None
    if "--without-compiled" in argv[4:]:
        i = argv.index("--without-compiled", 4)
        if len(argv) != i + 2 or i != 4:
            raise SystemExit(__doc__ or "wrong command; see README.md")
        without, argv = argv[i + 1].strip(), argv[:i]
    if len(argv) == 2 and argv[0] == "compare":
        return compare(Path(argv[1]).resolve(), HERE)
    if len(argv) == 4 and argv[0] in ("trial", "final"):
        return seal(argv[0] == "trial", *argv[1:], without)
    raise SystemExit(__doc__ or "wrong command; see README.md")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if stream:
            stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n", line_buffering=True)
    try:
        main(sys.argv[1:])
    except (Refused, run.Damaged, KeyError, TypeError, ValueError, OSError) as e:
        raise SystemExit("REFUSED, nothing was sealed or changed. %s" % (e if isinstance(e, (Refused, run.Damaged)) else "Something lacks or has the wrong form: %r" % e))
