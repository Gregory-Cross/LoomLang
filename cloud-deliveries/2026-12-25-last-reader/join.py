#!/usr/bin/env python3
"""Put the last series on main, step by step, on a NEW clone, and stop at the first difference. SOURCE is never touched.

    python -B join.py SOURCE NEW_FOLDER          all steps that SOURCE doesn't have yet: 41 to 92 on main 453d10ca, 71 to 92 where last-fit's 41 to 67 are in
    python -B join.py --show                     print the steps, and do nothing

It is last-fit's fit.py with one thing more: a step whose files all stand in SOURCE as the step leaves them, or as a later step
of the series does, counts as in. Of the parts A (41 to 45), B (51 to 56) and C (61 to 67) each is in whole or not at all.
SOURCE is a clone of LoomLang. One commit for each step, with the name that git is set to. Python 3.9 and git, no shell."""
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


def blobs(folder):
    """Every file of the last commit, with git's name for its bytes."""
    return {row.split("\t", 1)[1]: row.split()[2] for row in git(folder, "ls-tree", "-r", "-z", "HEAD").decode("utf-8").split("\0") if row}


def touched(raw):
    """Each file of a patch, with its blob before and after."""
    files, path = {}, None
    for line in raw.split(b"\n"):
        if line.startswith(b"diff --git a/"):
            path = line.decode("utf-8").rsplit(" b/", 1)[1]
        elif line.startswith(b"index ") and path:
            files[path], path = re.match(r"index (\w{40})\.\.(\w{40})", line.decode()).groups(), None
    return files


def already_in(plan, now):
    """The parts that SOURCE has: at the last step of a part that touches a file, the file must be as that step leaves it. A part that is in by halves ends the script."""
    done, new = set(), {r["name"]: touched((HERE / "series" / (r["name"] + ".patch")).read_bytes()) for r in plan}
    for part in dict.fromkeys(r["part"] for r in plan):
        steps, last, firsts = [r["name"] for r in plan if r["part"] == part], {}, {}
        for n in steps:
            for path, (before, after) in new[n].items():
                firsts.setdefault(path, before); last[path] = after
        later = [new[r["name"]] for r in plan if r["name"] > steps[-1]]
        here = {path: now.get(path, "0" * 40) for path in last}
        here = {p: last[p] if any(h == s[p][1] for s in later if p in s) else h for p, h in here.items()}      # a later step changed it once more
        if here == last:
            done |= set(steps)
        elif any(here[p] == last[p] != firsts[p] for p in last):
            stop(f"part {part} ({steps[0]} to {steps[-1]}) is in SOURCE by halves, or main changed one of its files since: " + ", ".join(p for p in last if here[p] not in (last[p], firsts[p])) [:300])
    return done


def look(folder, first):
    """What nobody wants in a public commit, or on Windows."""
    names = [x for x in git(folder, "diff", "--name-only", "-z", "--no-renames", first, "HEAD").decode("utf-8").split("\0") if x]
    every = blobs(folder)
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
        if n in every and (folder / n).read_bytes() != after:
            stop(f"{n} isn't on the disk as it is in the commit")
        was = set(before.split(b"\n"))
        for l in after.split(b"\n"):
            if l not in was and re.search(rb"[\w.+-]+@[\w-]+\.[a-z]{2,}\b|/home/\w+/|C:\\+Users\\+\w+", l):
                stop(f"{n} has a new line with an address or with somebody's folder: {l[:120]!r}")
    print(f"{len(names)} files changed or new; none made by a program, no address, no line end changed; the longest path has {max(map(len, names), default=0)} characters")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", nargs="?"); p.add_argument("folder", type=Path, nargs="?"); p.add_argument("--show", action="store_true")
    o = p.parse_args()
    plan = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))
    if {f.stem for f in (HERE / "series").glob("*.patch")} != {r["name"] for r in plan}:
        stop("plan.json doesn't name the same patches as the folder series")
    if o.show:
        print("\n".join(f"{r['part']}  {r['name']}" for r in plan)); return
    if o.source is None or o.folder is None:
        p.error("SOURCE and NEW_FOLDER")
    if o.folder.exists():
        stop(f"{o.folder} exists already; give a new name")
    if Path(o.source).is_dir() and o.folder.resolve().is_relative_to(Path(o.source).resolve()):
        stop(f"{o.folder} lies in SOURCE; name a folder outside it")
    if subprocess.run(["git", *SETTINGS, "clone", "-q", "--", o.source, str(o.folder)], env=QUIET).returncode:
        stop("git clone failed")
    clone = o.folder.resolve()
    for x in SETTINGS[1::2]:
        git(clone, "config", *x.split("=", 1))
    git(clone, "checkout", "-q", "-B", "last-series")
    first = git(clone, "rev-parse", "HEAD").decode().strip()
    print("on top of", first, git(clone, "log", "-1", "--format=%s").decode("utf-8").strip())
    print("commits as", git(clone, "var", "GIT_COMMITTER_IDENT").decode("utf-8").rsplit(" ", 2)[0], "- a push makes this public")
    for need in ("compiler/linux-compile.py", "reference/lean/E4-shelf/Shelf4.lean", "reference/lean/WHAT-IS-CHECKED.md", "reference/lean/E3/checks/texts.py"):
        if not (clone / need).is_file():
            stop(f"SOURCE's last commit has no {need}: it isn't the main that these patches were made for")
    done = already_in(plan, blobs(clone))
    print("in already:", " ".join(r["name"][:2] for r in plan if r["name"] in done) or "none of the steps")
    for row in plan:
        if row["name"] in done:
            continue
        name, raw = row["name"], (HERE / "series" / (row["name"] + ".patch")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != row["sha256"]:
            stop(f"series/{name}.patch isn't the file that was delivered: its digest differs. Was it changed by git or an editor (CR LF)?")
        files, now = touched(raw), blobs(clone)
        for path, (before, _) in files.items():
            if now.get(path, "0" * 40) != before:
                stop(f"before {name}: {path} isn't the file that the patch was made for ({before[:12]}, here {now.get(path, 'none')[:12]})")
        if git(clone, "apply", "--index", "-", given=raw, may_fail=True) is None:
            stop(f"{name} doesn't apply. Nothing of it is in; the clone stands at the step before it.")
        git(clone, "commit", "-q", "-F", "-", given=row["message"].encode("utf-8"))
        now = blobs(clone)
        for path, (_, after) in files.items():
            if now.get(path, "0" * 40) != after:
                stop(f"after {name}: {path} came out differently")
        print(git(clone, "rev-parse", "HEAD^{tree}").decode().strip(), name, flush=True)
    if git(clone, "status", "--porcelain").strip():
        stop("the clone isn't clean at the end")
    look(clone, first)
    print(f"All in. The clone is {clone}, branch last-series.")


if __name__ == "__main__":
    main()
