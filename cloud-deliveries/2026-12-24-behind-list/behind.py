#!/usr/bin/env python3
"""Put the two deliveries behind the whole list, step by step, on a NEW clone, and stop at the first difference. SOURCE is never touched.

    python -B behind.py SOURCE NEW_FOLDER              all: the digests (33), the run without its list (34 to 37), the proofs from the file (38 to 42)
    python -B behind.py SOURCE NEW_FOLDER --only A     33 and 34 to 37
    python -B behind.py SOURCE NEW_FOLDER --only B     33 and 38 to 42. A and B share no file, so either may come first
    python -B behind.py --show                         print the steps, and do nothing

SOURCE is a clone of LoomLang whose last commit has the whole list. 33 is left out if check_pins.py knows a1_once.py already, 37 if there is no page COMPILE.md (question 7
of the whole list). One commit for each step, with the name that git is set to. Needs Python 3.9 and git, no shell."""
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETTINGS = [x for s in ("core.autocrlf=false", "core.safecrlf=false", "core.eol=lf", "core.longpaths=true", "core.quotepath=false", "core.whitespace=-trailing-space,-blank-at-eof",
                        "commit.gpgsign=false", "apply.whitespace=nowarn", "commit.cleanup=whitespace", "core.hooksPath=.git/no-hooks") for x in ("-c", s)]
QUIET = {**{k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_") or k.upper().startswith(("GIT_AUTHOR_", "GIT_COMMITTER_", "GIT_CONFIG_"))}, "GIT_TERMINAL_PROMPT": "0"}


def stop(words):
    print("STOP: " + words)
    sys.exit(1)


def git(folder, *args, given=None, may_fail=False):
    p = subprocess.run(["git", *SETTINGS, *args], cwd=folder, env=QUIET, input=given, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode and not may_fail:
        stop("git " + " ".join(args[:3]) + ": " + p.stderr.decode("utf-8", "replace").strip()[-600:])
    return None if p.returncode else p.stdout


def blob(folder, path):
    row = git(folder, "ls-tree", "HEAD", "--", path).split()
    return row[2].decode() if row else "0" * 40


def touched(raw):
    """Each file of a patch, with its blob before and after."""
    files, path = {}, None
    for line in raw.split(b"\n"):
        if line.startswith(b"diff --git a/"):
            path = line.decode("utf-8").rsplit(" b/", 1)[1]
        elif line.startswith(b"index ") and path:
            files[path], path = re.match(r"index (\w{40})\.\.(\w{40})", line.decode()).groups(), None
    return files


def look(folder, first):
    """What nobody wants in a public commit, or on Windows."""
    names = [x for x in git(folder, "diff", "--name-only", "-z", "--no-renames", first, "HEAD").decode("utf-8").split("\0") if x]
    every = [x for x in git(folder, "ls-tree", "-r", "-z", "--name-only", "HEAD").decode("utf-8").split("\0") if x]
    if len({n.casefold() for n in every}) != len(every):
        stop("two names differ only in capitals")
    for n in names:
        before, after = git(folder, "show", f"{first}:{n}", may_fail=True) or b"", git(folder, "show", f"HEAD:{n}", may_fail=True) or b""
        if len(n) > 150:
            stop("a path is longer than 150 characters: " + n)
        if "__pycache__" in n or n.endswith((".pyc", ".o", ".olean")) or b"\0" in after:
            stop(f"{n} is no text that somebody wrote")
        if b"\r" in after and b"\r" not in before:
            stop(f"{n} has other line ends than before")
        if after and (folder / n).read_bytes() != after:
            stop(f"{n} isn't on the disk as it is in the commit")
        fresh = [l for l in after.split(b"\n") if l not in set(before.split(b"\n"))]
        for l in fresh:
            if re.search(rb"[\w.+-]+@[\w-]+\.[a-z]{2,}\b|/home/\w+/|C:\\+Users\\+\w+", l):
                stop(f"{n} has a new line with an address or with somebody's folder: {l[:120]!r}")
    print(f"{len(names)} files changed or new; none made by a program, no address, no line end changed; the longest path has {max(map(len, names), default=0)} characters")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", nargs="?"); p.add_argument("folder", type=Path, nargs="?"); p.add_argument("--only", choices="AB"); p.add_argument("--show", action="store_true")
    o = p.parse_args()
    plan = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))
    steps = [r for r in plan if o.only is None or r["part"] in ("0", o.only)]
    if {f.stem for f in (HERE / "series").glob("*.patch")} != {r["name"] for r in plan}:
        stop("plan.json doesn't name the same patches as the folder series")
    if o.show:
        print("\n".join(f"{r['part']}  {r['name']}" for r in steps)); return
    if o.source is None or o.folder is None:
        p.error("SOURCE and NEW_FOLDER are missing")
    if o.folder.exists():
        stop(f"{o.folder} exists already; give a new name")
    if subprocess.run(["git", *SETTINGS, "clone", "-q", "--", o.source, str(o.folder)], env=QUIET).returncode:
        stop("git clone failed")
    clone = o.folder.resolve()
    for x in SETTINGS[1::2]:
        git(clone, "config", *x.split("=", 1))
    git(clone, "checkout", "-q", "-B", "behind-list")
    print("commits as", git(clone, "var", "GIT_COMMITTER_IDENT").decode("utf-8").rsplit(" ", 2)[0], "- a push makes this public")
    first = git(clone, "rev-parse", "HEAD").decode().strip()
    if not (clone / "compiler/linux-compile.py").exists() or not (clone / "reference/lean/E4-shelf/Shelf4.lean").exists():
        stop("the whole list isn't in SOURCE's last commit; it goes in first")
    for row in steps:
        name, raw = row["name"], (HERE / "series" / (row["name"] + ".patch")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != row["sha256"]:
            stop(f"series/{name}.patch isn't the file that was delivered: its digest differs. Was it changed by git or an editor (CR LF)?")
        if name == "33-pins" and b"a1_once.py" in (clone / "compiler/check_pins.py").read_bytes():
            print(f"{name}: left out, check_pins.py knows a1_once.py already"); continue
        if name == "37-note-page" and not (clone / "docs/start/COMPILE.md").exists():
            print(f"{name}: left out, there is no page docs/start/COMPILE.md"); continue
        files = touched(raw)
        shared = {"docs/start/check_pages.py"}                       # it differs with the owner's answers, so only the lines around the change have to fit
        for path, (before, _) in files.items():
            if path not in shared and blob(clone, path) != before:
                stop(f"before {name}: {path} isn't the file that the patch was made for ({before[:12]}, here {blob(clone, path)[:12]})")
        if git(clone, "apply", "--index", "-", given=raw, may_fail=True) is None:
            stop(f"{name} doesn't apply. Nothing of it is in; the clone stands at the step before it.")
        git(clone, "commit", "-q", "-F", "-", given=row["message"].encode("utf-8"))
        for path, (_, after) in files.items():
            if path not in shared and blob(clone, path) != after:
                stop(f"after {name}: {path} came out differently")
        print(git(clone, "rev-parse", "HEAD^{tree}").decode().strip(), name, flush=True)
    if git(clone, "status", "--porcelain").strip():
        stop("the clone isn't clean at the end")
    look(clone, first)
    print(f"All in. The clone is {clone}, branch behind-list.")


if __name__ == "__main__":
    main()
