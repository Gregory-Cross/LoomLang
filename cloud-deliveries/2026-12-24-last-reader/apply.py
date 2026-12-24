#!/usr/bin/env python3
"""Put the series on a new clone, patch by patch, and stop at the first difference. Nothing else is touched.

    python -B apply.py SOURCE NEW_FOLDER                     the twelve patches of series, on the last commit of SOURCE
    python -B apply.py SOURCE NEW_FOLDER --owner a,b,d       and those of owner that the owner said yes to ("all": every one)
    python -B apply.py SOURCE NEW_FOLDER --until 11          stop after that patch of series
    python -B apply.py SOURCE NEW_FOLDER --rehearse          begin at main of today instead: first the patches that must be in before, a stand-in for the freeze, then the series

SOURCE is a clone of LoomLang or its address. The new clone gets the branch after-the-freeze, one commit for each patch. The commits carry the
name that git is set to. After each patch the tree of the repository is printed, and each file is compared with what it was here.
Needs Python 3.9 and git, no shell. --rehearse fetches the branches of the earlier deliveries from GitHub."""
import argparse, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = "https://github.com/Gregory-Cross/LoomLang.git"
SETTINGS = ["-c", "core.autocrlf=false", "-c", "core.safecrlf=false", "-c", "core.longpaths=true", "-c", "core.quotepath=false", "-c", "core.whitespace=-trailing-space,-blank-at-eof", "-c", "commit.gpgsign=false", "-c", "advice.detachedHead=false",
            "-c", "core.eol=lf", "-c", "apply.whitespace=nowarn", "-c", "commit.cleanup=whitespace", "-c", "core.hooksPath=.git/no-hooks"]
# Variables like GIT_DIR would send the commands to another repository; and git shall not wait for a name and a password.
QUIET = {**{k: v for k, v in os.environ.items() if k.upper() not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                                                                    "GIT_COMMON_DIR", "GIT_NAMESPACE", "GIT_PREFIX")}, "GIT_TERMINAL_PROMPT": "0"}
LONGEST = 150


def stop(words):
    print("STOP: " + words)
    sys.exit(1)


class Clone:
    def __init__(self, folder):
        self.folder = folder

    def git(self, *args, given=None, may_fail=False):
        p = subprocess.run(["git", *SETTINGS, *args], cwd=self.folder, env=QUIET, input=given, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if p.returncode and not may_fail:
            stop("git " + " ".join(args[:3]) + ": " + p.stderr.decode("utf-8", "replace").strip()[-600:])
        return None if p.returncode else p.stdout

    def line(self, *args):
        return self.git(*args).decode("utf-8").strip()

    def blobs(self, paths):
        """What each path is in the last commit: its id, or zeros if it isn't there."""
        out = self.git("ls-tree", "-r", "-z", "HEAD", "--", *paths).decode("utf-8").split("\0")
        have = {row.split("\t", 1)[1]: row.split()[2] for row in out if row}
        return {p: have.get(p, "0" * 40) for p in paths}

    def put(self, patch, message, name):
        if self.git("apply", "--index", "-", given=patch, may_fail=True) is None:
            stop(f"{name} doesn't apply. Nothing of it is in; the clone stands at the patch before it.")
        self.git("commit", "-q", "-F", "-", given=message)

    def mark(self, paths):
        """One number for all that the owner's patches can touch."""
        return hashlib.sha256(self.git("ls-tree", "HEAD", "--", *paths)).hexdigest()[:16]


def others(clone, plan):
    """The visitors' files that aren't as they were here, and the owner's patches that touch each."""
    out = clone.git("ls-tree", "-r", "-z", "HEAD", "--", *plan["marked"]).decode("utf-8").split("\0")
    now, was = {r.split("\t", 1)[1]: r.split()[2] for r in out if r}, plan["pages"]
    in_patch = {n: touched(read("owner", n)[0]) for n in plan["owner"]}
    rows = []
    for p in sorted({*now, *was}):
        if now.get(p) != was.get(p):
            hit = [n[0] for n, files in in_patch.items() if p in files]
            rows.append(f"  {p}: " + ("in the owner's " + ", ".join(hit) if hit else "in none of the owner's patches"))
    return "\n".join(rows)


def touched(patch):
    """The files of a patch, each with its id before and after."""
    found, path = {}, None
    for line in patch.split(b"\n"):
        if line.startswith(b"diff --git a/"):
            path = line.decode("utf-8").rsplit(" b/", 1)[1]
        elif line.startswith(b"index ") and path:
            found[path], path = re.match(r"index (\w{40})\.\.(\w{40})", line.decode()).groups(), None
    return found


def read(folder, name):
    """A patch and its message, after a look at the digest."""
    sums = dict(reversed(x.split(None, 1)) for x in (HERE / folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines())
    both = []
    for end in (".patch", ".msg"):
        raw = (HERE / folder / (name + end)).read_bytes()
        if hashlib.sha256(raw).hexdigest() != sums.get(name + end):
            stop(f"{folder}/{name}{end} isn't the file that was delivered: its digest differs. Was it changed by git or an editor (CR LF)?")
        both.append(raw)
    return both


def base(clone, plan):
    """Main of today, the patches that must be in before, and a stand-in for what the freeze adds."""
    for branch, commit, *paths in plan["before"]:
        clone.git("fetch", "-q", URL, "refs/heads/" + branch)
        if clone.git("cat-file", "-e", commit + "^{commit}", may_fail=True) is None:
            stop(f"{branch} no longer holds {commit}")
        for path in paths:
            clone.put(clone.git("show", f"{commit}:{path}"), Path(path).stem.encode(), path)
            print(f"  before: {clone.line('rev-parse', 'HEAD^{tree}')} {Path(path).stem}", flush=True)
    branch, commit, path = plan["freeze"]
    text = re.sub(rb"<<[^>]*>>", b"stand-in", clone.git("show", f"{commit}:{path}"))
    (clone.folder / "compiler/m2/editions/E4/FREEZE.md").write_bytes(text)
    table = clone.folder / "docs/design/DECISIONS.md"
    rows = table.read_bytes().split(b"\n")
    at = [i for i, x in enumerate(rows) if b"Zero shifted left" in x]
    if len(at) != 1:
        stop("the row in DECISIONS.md after which the stand-in goes was not found once")
    rows.insert(at[0] + 1, "| **STAND-IN · No `L` in a division.** | stand-in |".encode())
    table.write_bytes(b"\n".join(rows))
    clone.git("add", "compiler/m2/editions/E4/FREEZE.md", "docs/design/DECISIONS.md")
    clone.git("commit", "-q", "-m", "STAND-IN for the freeze of edition 4")
    print(f"  before: {clone.line('rev-parse', 'HEAD^{tree}')} stand-in for the freeze", flush=True)


def look(clone, first):
    """Names and line ends, for Windows."""
    names = [x for x in clone.git("ls-tree", "-r", "-z", "--name-only", "HEAD").decode("utf-8").split("\0") if x]
    folders = {"/".join(n.split("/")[:i]) for n in names for i in range(1, n.count("/") + 1)}
    folded = {}
    for n in [*names, *folders]:
        if folded.setdefault(n.casefold(), n) != n:
            stop(f"{n} and {folded[n.casefold()]} differ only in capitals")
    changed = [x for x in clone.git("diff", "--name-only", "-z", "--no-renames", first, "HEAD").decode("utf-8").split("\0") if x]
    long = [n for n in changed if len(n) > LONGEST]
    if long:
        stop("a path is longer than 150 characters: " + long[0])
    for n in changed:
        before, after = clone.git("show", f"{first}:{n}", may_fail=True), clone.git("show", f"HEAD:{n}", may_fail=True) or b""
        if b"\r" in after and b"\r" not in (before or b"") or before and before.count(b"\r\n") and not after.count(b"\r\n"):
            stop(f"{n} has other line ends than before")
        if after and (clone.folder / n).read_bytes() != after:
            stop(f"{n} isn't on the disk as it is in the commit")
    print(f"{len(changed)} files changed or new; the longest path has {max(map(len, changed))} characters; no two names differ only in capitals; no line end changed")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source"); p.add_argument("folder", type=Path)
    p.add_argument("--owner", default=""); p.add_argument("--until", type=int, default=99); p.add_argument("--rehearse", action="store_true")
    o = p.parse_args(); began = time.time()
    plan = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))
    owner = {n[0]: n for n in plan["owner"]}
    wanted = list(owner) if o.owner == "all" else [x for x in o.owner.replace(" ", "").split(",") if x]
    for x in wanted:
        if x not in owner:
            stop(f"there is no patch {x} for the owner; there are " + ", ".join(owner))
        for y in plan["needs"].get(x, []):
            if y not in wanted:
                stop(f"{owner[x]} needs {owner[y]}")
    series = [n for n in plan["series"] if int(n[:2]) <= o.until]
    if wanted and len(series) < 11:
        stop("the patches for the owner go on after patch 11")
    if "i" in wanted and len(series) < len(plan["series"]):
        stop(f"{owner['i']} needs {plan['series'][-1]}")
    if o.folder.exists():
        stop(f"{o.folder} exists already; give a new name")
    if subprocess.run(["git", *SETTINGS, "clone", "-q", "--", o.source, str(o.folder)], env=QUIET).returncode:
        stop("git clone failed")
    clone = Clone(o.folder.resolve())
    for x in SETTINGS[1::2]:
        if not x.startswith("core.hooksPath"):               # that one holds only for the commits made here
            clone.git("config", *x.split("=", 1))
    who = [clone.git("config", x, may_fail=True) for x in ("user.name", "user.email")]
    if None in who:
        stop("git has no name for the commits yet: git config --global user.name and user.email")
    print("The commits carry, and a push makes public: " + " ".join(x.decode("utf-8", "replace").strip() for x in who))
    clone.git("checkout", "-q", "-b", "after-the-freeze", *([plan["main"]] if o.rehearse else []))
    if o.rehearse:
        base(clone, plan)
    first = clone.line("rev-parse", "HEAD")
    print(f"begins at commit {first}\n          tree   {clone.line('rev-parse', 'HEAD^{tree}')}")
    for name in series:
        patch, message = read("series", name)
        files = touched(patch)
        for path, ident in clone.blobs(list(files)).items():
            if ident != files[path][0]:
                stop(f"before {name}: {path} isn't the file that the patch was made for ({ident[:12]}, here {files[path][0][:12]})")
        clone.put(patch, message, name)
        for path, ident in clone.blobs(list(files)).items():
            if ident != files[path][1]:
                stop(f"after {name}: {path} came out differently ({ident[:12]}, here {files[path][1][:12]})")
        print(f"{clone.line('rev-parse', 'HEAD^{tree}')} {name}, {len(files)} files as here", flush=True)
    got, done = clone.mark(plan["marked"]), ""
    if len(series) > 10 and got != plan["marks"]["base"]:
        stop(f"all of series is in and right, but the visitors' pages aren't those that the owner's patches were made for ({got}, here {plan['marks']['base']}). See INSTALL.md, 'A difference'. Not as they were:\n" + others(clone, plan))
    for x in (x for x in owner if x in wanted):
        patch, message = read("owner", owner[x])
        clone.put(patch, message, owner[x])
        done += x
        got, want = clone.mark(plan["marked"]), plan["marks"].get(done)
        if got != want:
            stop(f"after {owner[x]}: the pages are {got}, here they were {want}")
        print(f"{clone.line('rev-parse', 'HEAD^{tree}')} {owner[x]}, pages as here ({got})", flush=True)
    if clone.git("status", "--porcelain").strip():
        stop("the clone isn't clean at the end")
    look(clone, first)
    print(f"All in, {time.time() - began:.0f} s. The clone is {clone.folder}, branch after-the-freeze.")


if __name__ == "__main__":
    main()
