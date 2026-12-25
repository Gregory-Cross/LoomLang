#!/usr/bin/env python3
"""Put the whole list on a new clone, step by step, and stop at the first difference. Nothing else is touched.

    python -B apply.py SOURCE NEW_FOLDER                        the series, on the last commit of SOURCE
    python -B apply.py SOURCE NEW_FOLDER --yes 1,3,4            and what belongs to the questions that got a yes ("all": every one)
    python -B apply.py SOURCE NEW_FOLDER --yes all --not 23     a yes to question 4, but without program 23
    python -B apply.py SOURCE NEW_FOLDER --until 27             stop after that step of the series
    python -B apply.py SOURCE NEW_FOLDER --yes all --rehearse   with a stand-in for the record of the freeze, if there is none yet
    python -B apply.py --show 1,3                               print the steps, and do nothing

SOURCE is a clone of LoomLang or its address. The new clone gets the branch whole-list, one commit for each step; the commits carry the name that git is
set to. Files that one question alone touches come from owner/*.patch. Files that several touch stand in pages/ with marks: ⟦2⟧text⟦/⟧ stands only with a
yes to 2, ⟦!2⟧ only without; & | ! ( ) join conditions. Needs Python 3.9 and git, no shell."""
import argparse, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FREEZE = "compiler/m2/editions/E4/FREEZE.md"
SETTINGS = [x for s in ("core.autocrlf=false", "core.safecrlf=false", "core.eol=lf", "core.longpaths=true", "core.quotepath=false", "core.whitespace=-trailing-space,-blank-at-eof",
                        "commit.gpgsign=false", "advice.detachedHead=false", "apply.whitespace=nowarn", "commit.cleanup=whitespace", "core.hooksPath=.git/no-hooks") for x in ("-c", s)]
# Variables like GIT_DIR would send the commands to another repository; and git shall not wait for a name and a password.
QUIET = {**{k: v for k, v in os.environ.items() if k.upper() not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                                                                    "GIT_COMMON_DIR", "GIT_NAMESPACE", "GIT_PREFIX")}, "GIT_TERMINAL_PROMPT": "0"}
MARK = re.compile("⟦([^⟧]*)⟧")


def stop(words):
    print("STOP: " + words)
    sys.exit(1)


# ---- the marks

def holds(cond, yes):
    if not re.fullmatch(r"[0-9&|!()]+", cond):
        raise ValueError("no condition: " + cond)
    spelled = re.sub(r"\d+", lambda m: str(m[0] in yes), cond).replace("&", " and ").replace("|", " or ").replace("!", " not ")
    return eval(spelled.strip(), {"__builtins__": {}})


def render(text, yes, digest):
    out, stack, at = [], [True], 0
    for m in MARK.finditer(text):
        if stack[-1]:
            out.append(text[at:m.start()])
        at, c = m.end(), m[1]
        if c == "/":
            stack.pop()
            if not stack:
                raise ValueError("one ⟦/⟧ too many")
        elif c.startswith("sha256 "):
            if stack[-1]:
                out.append(digest(c[7:]))
        else:
            stack.append(holds(c, yes) and stack[-1])
    if len(stack) != 1:
        raise ValueError("a mark is left open")
    return "".join(out) + text[at:]


def page(name, yes):
    """The bytes of a shared file for these answers; None if it isn't there then."""
    text = render((HERE / "pages" / name).read_bytes().decode("utf-8"), yes, lambda other: hashlib.sha256(page(other, yes)).hexdigest())
    return text.encode("utf-8") or None


def relevant(plan, name, yes):
    return ",".join(x for x in plan["pages"][name]["asks"] if x in yes)


# ---- the clone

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

    def patch(self, folder, row):
        """A patch into the index and on the disk, after a look at its digest and at the files that it was made for."""
        raw = (HERE / folder / (row["name"] + ".patch")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != row["sha256"]:
            stop(f"{folder}/{row['name']}.patch isn't the file that was delivered: its digest differs. Was it changed by git or an editor (CR LF)?")
        files, path = {}, None
        for line in raw.split(b"\n"):
            if line.startswith(b"diff --git a/"):
                path = line.decode("utf-8").rsplit(" b/", 1)[1]
            elif line.startswith(b"index ") and path:
                files[path], path = re.match(r"index (\w{40})\.\.(\w{40})", line.decode()).groups(), None
        for path, ident in self.blobs(list(files)).items():
            if ident != files[path][0]:
                stop(f"before {row['name']}: {path} isn't the file that the patch was made for ({files[path][0][:12]}, here {ident[:12]})")
        if self.git("apply", "--index", "-", given=raw, may_fail=True) is None:
            stop(f"{row['name']} doesn't apply. Nothing of it is in; the clone stands at the step before it.")
        return files

    def commit(self, message, name):
        self.git("commit", "-q", "-F", "-", given=message.encode("utf-8"))
        print(self.line("rev-parse", "HEAD^{tree}"), name, flush=True)


def look(clone, first):
    """Names and line ends, for Windows."""
    names = [x for x in clone.git("ls-tree", "-r", "-z", "--name-only", "HEAD").decode("utf-8").split("\0") if x]
    folded = {}
    for n in {*names, *("/".join(n.split("/")[:i]) for n in names for i in range(1, n.count("/") + 1))}:
        if folded.setdefault(n.casefold(), n) != n:
            stop(f"{n} and {folded[n.casefold()]} differ only in capitals")
    changed = [x for x in clone.git("diff", "--name-only", "-z", "--no-renames", first, "HEAD").decode("utf-8").split("\0") if x]
    if any(len(n) > 150 for n in changed):
        stop("a path is longer than 150 characters: " + max(changed, key=len))
    for n in changed:
        before, after = clone.git("show", f"{first}:{n}", may_fail=True) or b"", clone.git("show", f"HEAD:{n}", may_fail=True) or b""
        if b"\r" in after and b"\r" not in before or before.count(b"\r\n") and after and not after.count(b"\r\n"):
            stop(f"{n} has other line ends than before")
        if after and (clone.folder / n).read_bytes() != after:
            stop(f"{n} isn't on the disk as it is in the commit")
    print(f"{len(changed)} files changed or new; the longest path has {max(map(len, changed), default=0)} characters; no two names differ only in capitals; no line end changed")


def answers(plan, yes, no):
    """The parts that get a yes, in the order in which they go in."""
    parts = plan["parts"]                        # "4" stands for its programs
    split = lambda s: [x for x in s.replace(" ", "").split(",") if x]
    wide = lambda xs: {y for x in xs for y in (plan["wide"].get(x) or [x])}
    asked = wide([*parts] if yes == "all" else split(yes))
    left = wide(split(no))
    for x in asked | left:
        if x not in parts:
            stop(f"there is no question or program {x}; there are {', '.join([*plan['wide'], *parts])}")
    got = asked - left
    for x in got:
        for y in parts[x]["needs"]:
            if y not in got:
                stop(f"{x} ({parts[x]['title']}) needs {y} ({parts[y]['title']})")
    return [x for x in parts if x in got]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", nargs="?"); p.add_argument("folder", type=Path, nargs="?")
    p.add_argument("--yes", default=""); p.add_argument("--not", dest="no", default=""); p.add_argument("--until", type=int, default=99)
    p.add_argument("--rehearse", action="store_true"); p.add_argument("--show")
    o = p.parse_args(); began = time.time()
    plan = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))
    got = answers(plan, o.yes if o.show is None else o.show, o.no)
    for folder, rows in (("series", plan["series"]), ("owner", plan["parts"].values())):
        if {f.stem for f in (HERE / folder).glob("*.patch")} != {r["name"] for r in rows if r["sha256"]}:
            stop(f"plan.json doesn't name the same patches as the folder {folder}")
    if o.show is not None:
        print("\n".join(["series/" + r["name"] for r in plan["series"]] + ["owner/" + plan["parts"][x]["name"] + ("" if plan["parts"][x]["sha256"] else ", only in pages/") for x in got]))
        return
    if o.source is None or o.folder is None:
        p.error("SOURCE and NEW_FOLDER are missing")
    series = [r for r in plan["series"] if int(r["name"][:2]) <= o.until]
    if got and len(series) < len(plan["series"]):
        stop("the owner's part goes on after the whole series")
    if o.folder.exists():
        stop(f"{o.folder} exists already; give a new name")
    if subprocess.run(["git", *SETTINGS, "clone", "-q", "--", o.source, str(o.folder)], env=QUIET).returncode:
        stop("git clone failed")
    clone = Clone(o.folder.resolve())
    for x in SETTINGS[1::2]:
        clone.git("config", *x.split("=", 1))
    clone.git("checkout", "-q", "-B", "whole-list")
    print("commits as", clone.line("var", "GIT_COMMITTER_IDENT").rsplit(" ", 2)[0], "- a push makes this public")
    first = clone.line("rev-parse", "HEAD")
    print(clone.line("rev-parse", "HEAD^{tree}"), "before, commit", first[:8])
    if not (clone.folder / FREEZE).exists():
        if not (clone.folder / FREEZE).parent.exists():
            stop("edition 4 isn't in this main")
        if o.rehearse:
            (clone.folder / FREEZE).write_bytes(b"# The freeze of edition 4\n\nA stand-in, for a rehearsal.\n")
            clone.git("add", FREEZE); clone.commit("STAND-IN for the record of the freeze of edition 4", "stand-in for the record of the freeze")
        elif got:
            stop(f"there is no {FREEZE}: the owner's pages say that edition 4 is frozen. The series alone can go in; or try with --rehearse")
    for row in series:
        files = clone.patch("series", row)
        clone.commit(row["message"], row["name"])
        for path, ident in clone.blobs(list(files)).items():
            if ident != files[path][1]:
                stop(f"after {row['name']}: {path} came out differently ({ident[:12]}, here {files[path][1][:12]})")
    if got:
        for name, info in plan["pages"].items():     # is each shared file what the marks were made for?
            want = page(name, set())
            raw = clone.git("show", "HEAD:" + name, may_fail=True)
            if raw != want:
                stop(f"{name} isn't the file that the marks in pages/ were made for. See INSTALL.md, 'A difference'")
    for n, x in enumerate(got):
        row, yes = plan["parts"][x], set(got[:n + 1])
        if row["sha256"]:                        # else all its text stands in pages/
            clone.patch("owner", row)
        for name, info in plan["pages"].items():
            raw, path = page(name, yes), clone.folder / name
            if hashlib.sha256(raw or b"").hexdigest()[:16] != info["is"][relevant(plan, name, yes)]:
                stop(f"{name} came out differently with a yes to {', '.join(sorted(yes, key=int))}")
            if raw is None:
                if path.exists():
                    path.unlink()
            elif not path.exists() or path.read_bytes() != raw:
                path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(raw)
        clone.git("add", "-A")
        clone.commit(row["message"], row["name"])
    if clone.git("status", "--porcelain").strip():
        stop("the clone isn't clean at the end")
    look(clone, first)
    print(f"All in, {time.time() - began:.0f} s: {len(series)} steps of the series" + (f", and the owner's {', '.join(got)}" if got else "") + f". The clone is {clone.folder}, branch whole-list.")


if __name__ == "__main__":
    main()
