"""The record of the freeze of an edition: fills FREEZE.md from its draft, and checks it.

  freeze.py fill DRAFT OUT --commit C --images FOLDER --review PACKAGE --g21 DOCUMENT --record FILE [--record FILE ...] [--repo .]
  freeze.py check FREEZE.md --images FOLDER [--repo .]
  freeze.py record FREEZE.md FILE [FILE ...]

fill writes OUT only if no gap <<NAME>> is open and every check holds; it never overwrites. All values are computed, none is typed.
An owner record is a JSON file with: owner_words or owner_message; log or session_log, line and raw_line_sha256 (the raw line, with or without its line end);
timestamp; page, the SHA-256 of EDITION.md with the answer in it; and covers, a list of the points that the answer says yes to: freeze, prices, image-runs-later, counting, free-steps.
PACKAGE is the folder of the set's review; one of its .md or .json files must name the SHA-256 of the set's run.py.
Exit 0: done or AGREES. Exit 1: REFUSED or DIFFERS, with every reason. Nothing here judges what the owner meant: read the words.
No script can see who typed the owner's words: a session that Claude A starts logs its first message as a person's. The log must be that of the session
in which the owner writes, and only a person can know which one that is."""
import argparse, datetime, gzip, hashlib, json, os, re, subprocess, sys
from pathlib import Path

E = "compiler/m2/editions/E3/"
PAGE, DESCRIPTOR, TESTS, QUESTIONS = E + "EDITION.md", E + "descriptor.json", E + "tests", E + "QUESTIONS.md"
RUN, PINS = "reference/ocaml/run.py", "reference/lean/E3/checks/pins.json"
RECORD, INPUT, SOURCES = E + "FREEZE.md", "reference/ocaml/PROGRAM-INPUT.md", "reference/ocaml/src"
ROWS = {PAGE: "stays", DESCRIPTOR: "stays", TESTS: "stays", INPUT: "goes on", SOURCES: "goes on", RUN: "goes on", "regular/evaluator.exe": "not in Git", "probe/evaluator.exe": "not in Git"}
SEAL = re.compile(rb'(?m)^SEAL = "([^"\r\n]*)"')
ROW = re.compile(r"^\| ([^|]+) \| `([^`]+)` \| (\S+) \| (\S+) \| ([^|]+) \|$", re.M)
GAP = re.compile(r"<<(\w+)>>")
POINTS = {"freeze", "prices", "image-runs-later", "counting", "free-steps"}
# Inside a hook GIT_DIR names another repository, and a replaced object (git replace) has other bytes than its name says.
ENV = dict({k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}, GIT_NO_REPLACE_OBJECTS="1")
sha = lambda b: hashlib.sha256(b).hexdigest()
blob = lambda b: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def strict(raw):
    """JSON in which no object has a member twice: of two, Python would silently take the last."""
    def once(pairs):
        d = dict(pairs)
        if len(d) != len(pairs): raise ValueError("a member stands twice")
        return d
    return json.loads(raw, object_pairs_hook=once)


class Repo:
    def __init__(self, path, commit):
        self.path = str(path)
        if self.git("rev-parse", "--is-shallow-repository").strip() != b"false": raise ValueError("a shallow copy of the repository can't show its history; take a whole one")
        self.commit = self.git("rev-parse", "--verify", commit + "^{commit}").decode().strip()

    def git(self, *a, **k):
        x = subprocess.run(["git", "-C", self.path, "-c", "core.quotepath=false", *a], capture_output=True, env=ENV, **k)
        if x.returncode: raise ValueError("git %s: %s" % (" ".join(a[:2]), x.stderr.decode(errors="replace").strip()))
        return x.stdout

    def on_main(self):
        """The commit must be HEAD or before it."""
        if self.commit not in self.git("rev-list", "HEAD").decode().split(): raise ValueError("the commit isn't in the history of HEAD")

    def files(self, folder):
        """{path in the folder: bytes} at the commit, read as Git stores them."""
        rows = [r.split("\t", 1) for r in self.git("ls-tree", "-r", "-z", self.commit, "--", folder + "/").decode().split("\0") if r]
        out, at, files = self.git("cat-file", "--batch", input="".join(r[0].split()[2] + "\n" for r in rows).encode()), 0, {}
        for _, name in rows:
            end = out.index(b"\n", at); size = int(out[at:end].split()[2]); files[name[len(folder) + 1:]] = out[end + 1:end + 1 + size]; at = end + 2 + size
        return files

    def read(self, path):
        return self.git("cat-file", "blob", self.commit + ":" + path)

    def pair(self, path):
        """SHA-256 and Git name of a file or a folder at the commit."""
        name = self.git("rev-parse", "--verify", self.commit + ":" + path).decode().strip()
        kinds = {r.split()[0] for r in self.git("ls-tree", "-r", "-z", self.commit, "--", path).decode().split("\0") if r}
        if kinds != {"100644"}: raise ValueError("%s holds something else than plain files (%s)" % (path, ", ".join(sorted(kinds)) or "nothing"))
        if self.git("cat-file", "-t", name).strip() == b"blob": return sha(self.read(path)), name
        files = self.files(path); return sha("".join("%s  %s\n" % (sha(files[f]), f) for f in sorted(files)).encode()), name


def pairs(text, repo, images):
    """What each row of the table should say: {path: (sha256, Git name)}. Reasons go to bad."""
    out, bad = {}, []; rows = ROW.findall(text)
    if len(rows) != 8 or {r[1]: r[4] for r in rows} != ROWS: bad.append("the table hasn't the eight rows of this edition, each with its word for main")
    for what, path, _, _, main in rows:
        try:
            if main == "not in Git": b = (images / path).read_bytes(); out[path] = sha(b), blob(b)
            else: out[path] = repo.pair(path)
        except (OSError, ValueError) as e: bad.append("%s: %s" % (what, e))
    return out, bad


def judge_edition(repo, have):
    """Do the page, its pin, the descriptor, the images and the test set belong together, and is the page the decided one?"""
    bad = []; need = lambda ok, why: ok or bad.append(why)
    page, q = repo.read(PAGE).decode(), repo.read(QUESTIONS).decode()
    need("**DECIDED · Edition 3.**" in page and "PROPOSED" not in page, "the page isn't the decided one (OWNER.patch)")
    need(strict(repo.read(PINS)).get(PAGE) == have.get(PAGE, "?")[0], "pins.json names another page")
    need(have.get(DESCRIPTOR, "?")[0] in page, "the page doesn't name this descriptor")
    need("before this edition closes" not in q, "QUESTIONS.md: the image and cleanup runs come before the freeze")
    pinned = dict(re.findall(r'"(regular|probe)": \(\d+, "([0-9a-f]{64})"\)', repo.read(RUN).decode()))
    for k in ("regular", "probe"): need(k in pinned and have.get(k + "/evaluator.exe", "?")[0] == pinned.get(k), "the %s image isn't the one that reference/ocaml/run.py names" % k)
    fact = {}
    try:
        t = repo.files(TESTS); need(t, "there is no test set at the commit"); top = strict(t["set.json"])
        seal = [s.decode() for s in SEAL.findall(t["run.py"])]; need(seal == [sha(t["set.json"])], "the test set: run.py doesn't name this set.json")
        need(top.get("edition") == {"EDITION.md": have.get(PAGE, "?")[0], "descriptor.json": have.get(DESCRIPTOR, "?")[0]}, "the test set is sealed for another page or descriptor")
        need(top.get("trial") is False and strict(t["open.json"]) == [], "the test set: its seal is a trial, or open.json still lists a point")
        sealed = Repo(repo.path, top["page_commit"]); sealed.on_main(); need(all(sealed.pair(p) == have.get(p) for p in (PAGE, DESCRIPTOR)), "the test set names a commit with another page or descriptor")
        there = dict(t); there["records.jsonl"] = gzip.decompress(there.pop("records.jsonl.gz"))
        for n, h in top["files"].items(): need(n in there and sha(there[n]) == h, "the test set: %s isn't the sealed one" % n)
        for n, h in top["tools"].items(): need(n in t and sha(SEAL.sub(b'SEAL = ""', t[n])) == h, "the test set: %s isn't the sealed one" % n)
        rows = [strict(l) for l in t["expected.jsonl"].decode().split("\n") if l]
        docs = {n[10:-5]: sha(b) for n, b in t.items() if n.startswith("documents/")}
        need(docs == {r["name"]: r["document"] for r in rows} and len(docs) == len(rows) == top["documents"] > 0, "the test set: the documents aren't the listed ones")
        more = set(there) - {"set.json"} - set(top["files"]) - set(top["tools"]) - {"documents/%s.json" % n for n in docs}; need(not more, "the test set has files that its seal doesn't name: " + ", ".join(sorted(more)))
        fact = dict(DOCUMENTS=str(len(docs)), SEAL=seal[0] if seal else "?", RUNPY=sha(t["run.py"])); fact["names"] = set(docs)
    except (KeyError, TypeError, ValueError, AttributeError, OSError, EOFError) as e: bad.append("the test set can't be read: %r" % e)
    needs = {"freeze", "prices", "image-runs-later"} | ({"counting"} if "Way of counting." in page else set()) | ({"free-steps"} if "Free steps." in page else set())
    return fact, needs, bad


def by_person(j):
    """Is the line marked as a person's: a typed message, or one that waited in the queue? A line of the queue itself (queue-operation) doesn't say who wrote it.
    A line without the mark doesn't count: a summary that the program writes when a session grows long has none."""
    a = j.get("attachment") or {}
    if j.get("type") == "attachment": return a.get("type") == "queued_command" and (a.get("origin") or {}).get("kind") == "human"
    return j.get("type") == "user" and not j.get("isMeta") and not j.get("isCompactSummary") and (j.get("origin") or {}).get("kind") == "human"


def text_of(j):
    """What was written in the message, without its other members: `user` stands in each line as the role."""
    x = (j.get("attachment") or {}).get("prompt") if j.get("type") == "attachment" else (j.get("message") or {}).get("content")
    return [x] if isinstance(x, str) else [c["text"] for c in x or () if isinstance(c, dict) and c.get("type") == "text" and isinstance(c.get("text"), str)]


def judge_record(path, page):
    """The line of the log that the record names must exist, have that hash, be a person's message and hold the words quoted."""
    bad = []; raw = Path(path).read_bytes(); d = strict(raw); words = d.get("owner_words") or d.get("owner_message"); log = d.get("session_log") or d.get("log"); line = b""
    try:
        with open(log, "rb") as f:
            for n, line in enumerate(f, 1):
                if n == d["line"]: break
            else: line = b""
        if d["raw_line_sha256"] not in (sha(line), sha(line.rstrip(b"\r\n"))): bad.append("the log's line isn't the one of the record")
        else:
            j = json.loads(line)
            if not by_person(j): bad.append("the log's line isn't a person's message, or doesn't say so; name the line where the message was delivered")
            if not isinstance(words, str) or not words.strip() or not any(words in x for x in text_of(j)): bad.append("the quoted words aren't in the log's line")
            if d.get("timestamp") != j.get("timestamp"): bad.append("another time than the log's line")
    except (OSError, KeyError, TypeError, ValueError) as e: bad.append("can't be followed to the log: %r" % e)
    if not page or d.get("page") != page: bad.append("the answer isn't for this page (member `page`)")
    covers = d.get("covers"); ok = isinstance(covers, list) and all(isinstance(c, str) for c in covers)
    if not ok: bad.append("has no list `covers`")
    elif set(covers) - POINTS: bad.append("covers has a word that this program doesn't know: " + ", ".join(sorted(set(covers) - POINTS)))
    return sha(raw), set(covers) if ok else set(), ["%s: %s" % (Path(path).name, b) for b in bad]


def fill(a):
    bad = []; draft = a.draft.read_text(encoding="utf-8"); text = "\n".join(l for l in draft.split("\n") if not l.startswith("DRAFT · ")).replace("\n\n\n", "\n\n")
    if a.out.exists(): bad.append("%s exists already" % a.out)
    repo = Repo(a.repo, a.commit); repo.on_main(); have, b = pairs(text, repo, a.images); bad += b
    fact, needs, b = judge_edition(repo, have); bad += b; names = fact.pop("names", set())
    v = dict(fact, COMMIT=repo.commit, DATE=datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z"))
    for k in ("regular", "probe"):
        if have.get(k + "/evaluator.exe"): v[k.upper()] = have[k + "/evaluator.exe"][0]
    if a.g21 in names: v["G21"] = a.g21
    else: bad.append("no document %r in the test set" % a.g21)
    if a.review and (a.review / "OUTPUT_BINDINGS.json").is_file():
        if not any(fact.get("RUNPY", "?").encode() in p.read_bytes().lower() for p in a.review.rglob("*") if p.suffix in (".md", ".json")): bad.append("the review doesn't name the SHA-256 of this set's run.py")
        v["REVIEW"] = "`%s` (OUTPUT_BINDINGS.json `%s`)" % (a.review.name, sha((a.review / "OUTPUT_BINDINGS.json").read_bytes()))
    seen, covers = [], set(); files = [Path(r).name for r in a.record or ()]
    if len(set(files)) != len(files) or not all(n.endswith(".json") for n in files): bad.append("the owner's records must be .json files with different names, or `record` can't find them later")
    for r in a.record or ():
        h, c, b = judge_record(r, have.get(PAGE, [None])[0]); bad += b; covers |= c; seen.append("`%s` (SHA-256 `%s`)" % (Path(r).name, h))
    if seen: v["RECORDS"] = ", ".join(seen)
    if needs - covers: bad.append("the owner's answer doesn't cover: " + ", ".join(sorted(needs - covers)))
    elif covers: v["COVERS"] = ", ".join(sorted(covers))
    text = ROW.sub(lambda m: "| %s | `%s` | `%s` | `%s` | %s |" % (m[1], m[2], *have[m[2]], m[5]) if m[2] in have else m[0], text)
    text = GAP.sub(lambda m: v.get(m[1], m[0]), text)
    if GAP.search(text): bad.append("open gaps: " + ", ".join(sorted(set(GAP.findall(text)))))
    if re.search(r"[A-Za-z]:\\|@\w|/home/|/Users/", text): bad.append("the text holds a private path or an address")
    if bad: return done("REFUSED, nothing written", bad)
    a.out.write_bytes(text.encode()); print("written", a.out.name, sha(text.encode())); return 0


def check(a):
    text = a.file.read_text(encoding="utf-8"); c = re.search(r"bytes of commit `([0-9a-f]{40})`", text)
    if GAP.search(text) or "DRAFT · " in text or not c: return done("DIFFERS", ["this is a draft, not a record of a freeze"])
    repo = Repo(a.repo, c[1]); repo.on_main(); have, bad = pairs(text, repo, a.images); fact, needs, b = judge_edition(repo, have); bad += b; now = Repo(a.repo, "HEAD")
    if now.read(RECORD) != a.file.read_bytes().replace(b"\r\n", b"\n"): bad.append("this file isn't the FREEZE.md of HEAD")
    # In all the history, also in each parent of a merge, FREEZE.md is missing or has these bytes. A count of commits would take the merge of an older branch for a change.
    past = [r[1:].split()[:4] for r in now.git("log", "--full-history", "--diff-merges=separate", "--raw", "--no-abbrev", "--no-renames", "--format=", "HEAD", "--", RECORD).decode().split("\n") if r]
    if {x for r in past for x in zip(r[:2], r[2:])} - {("000000", "0" * 40)} != {("100644", now.git("rev-parse", "HEAD:" + RECORD).decode().strip())}: bad.append("FREEZE.md was changed after the commit that brought it")
    said = re.search(r"It covers: ([^\n]*)\.", text)
    if not said or needs - set(said[1].split(", ")): bad.append("the answer that it names doesn't cover all that the page says")
    for what, path, s, g, main in ROW.findall(text):
        if path in have and (s, g) != tuple("`%s`" % x for x in have[path]): bad.append("%s: not the bytes of the table" % what)
        if main == "stays":
            try: same = now.pair(path)[1] == have.get(path, "??")[1]
            except ValueError: same = False
            if not same: bad.append("%s: changed on main since the freeze" % what)
    for k in ("DOCUMENTS", "SEAL", "RUNPY"):
        if not re.search(r"(?<![0-9a-f])%s(?![0-9a-f])" % re.escape(fact.get(k, "?")), text): bad.append("the test set: another %s than in the text" % k)
    return done("DIFFERS" if bad else "AGREES", bad)


def record(a):
    text, bad = a.file.read_text(encoding="utf-8"), []; named = dict(re.findall(r"`([^`]+\.json)` \(SHA-256 `([0-9a-f]{64})`\)", text)); got = set()
    said = re.search(r"It covers: ([^\n]*)\.", text); covers = set(); page = {r[1]: r[2].strip("`") for r in ROW.findall(text)}.get(PAGE)
    for f in a.files:
        h, c, b = judge_record(f, page); bad += b; covers |= c; got.add(f.name)
        if named.get(f.name) != h: bad.append("%s isn't the file that the freeze names" % f.name)
    if set(named) != got or not got: bad.append("the freeze names: " + (", ".join(sorted(named)) or "no record"))
    if not said or set(said[1].split(", ")) != covers: bad.append("the freeze says that it covers something else")
    if not bad:
        for f in a.files: d = strict(f.read_bytes()); print("%s | %s | line %s of %s\n%s\n" % (f.name, d["timestamp"], d["line"], Path(d.get("session_log") or d.get("log")).name, d.get("owner_words") or d.get("owner_message")))
        print("No script can see who typed these words. Is this the log of the session in which the owner writes?")
    return done("DIFFERS" if bad else "AGREES", bad)


def done(word, bad):
    for b in bad: print("-", b)
    print(word); return 1 if bad else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8"); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(required=True)
    x = s.add_parser("fill"); x.set_defaults(go=fill); x.add_argument("draft", type=Path); x.add_argument("out", type=Path); x.add_argument("--commit", required=True); x.add_argument("--images", type=Path, required=True)
    x.add_argument("--review", type=Path); x.add_argument("--g21"); x.add_argument("--record", type=Path, action="append"); x.add_argument("--repo", type=Path, default=Path("."))
    x = s.add_parser("check"); x.set_defaults(go=check); x.add_argument("file", type=Path); x.add_argument("--images", type=Path, required=True); x.add_argument("--repo", type=Path, default=Path("."))
    x = s.add_parser("record"); x.set_defaults(go=record); x.add_argument("file", type=Path); x.add_argument("files", type=Path, nargs="+")
    a = p.parse_args()
    try: return a.go(a)
    except (OSError, ValueError) as e: return done("REFUSED", [str(e)])


if __name__ == "__main__":
    sys.exit(main())
