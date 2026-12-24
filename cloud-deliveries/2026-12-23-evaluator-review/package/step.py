"""One commit of the evaluator's next change: apply it, build it, pin it, test it, commit it. Python 3.12 or later (check_pins.py needs that), no other package.

    python step.py try NAME        in the root of the repository. NAME: 1 to 4, on the nine patches of edition 4 and the commit that names their images
    python step.py commit NAME     commits it, if exactly this content passed "try"
    python step.py undo NAME       takes a step back that isn't committed yet
    python step.py base            before step 1: builds main's own probe image, for the source gate
    python step.py state           says which step is next

Environment: LOOM_OCAML_TOOLCHAIN as always, LOOM_STEP a folder outside the repository for builds and logs (it is made).
On Linux the images are built with the OCaml that is there, and the source gate and check_pins.py are left out: a rehearsal in a clone, never for main."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE, REPO, WINDOWS = Path(__file__).resolve().parent, Path.cwd().resolve(), os.name == "nt"
RUNNER, PIN = "reference/ocaml/run.py", "compiler/m2/development/stream_reference.py"
IMAGE = r'(?m)^(    "%s": )\(\d+, "[0-9a-f]{64}"\),'
SET = "compiler/m2/editions/E3/tests/run.py"
SET4 = "compiler/m2/editions/E4/tests/run.py"


def git(*words, ok=(0,)):
    p = subprocess.run(["git", *words], cwd=REPO, capture_output=True, text=True, encoding="utf-8")
    if p.returncode not in ok:
        raise SystemExit("STOP git %s: %s" % (words[0], (p.stderr or p.stdout).strip()))
    return p.stdout.strip()


def plain(path):
    """The digest of a file, without what only the PC can write into it: the images in run.py, and the digest of run.py."""
    if not (REPO / path).is_file():
        return None
    data = (REPO / path).read_bytes()
    if path == RUNNER:
        text = data.decode("utf-8")
        for kind in ("regular", "probe"):
            text = re.sub(IMAGE % kind, r"\1IMAGE,", text)
        data = text.encode("utf-8")
    return sha256(data).hexdigest()


def rows(side):
    """The variants (main, or after the seven operations) and steps whose files stand on this side, before or after."""
    table = json.loads((HERE / "files.json").read_bytes())
    return [(kind, name) for kind, steps in table.items() for name, files in steps.items() if all(plain(f) == d[side] for f, d in files.items())], table


def place(name, side):
    found, table = rows(side)
    kinds = [kind for kind, n in found if n == name]
    if len(kinds) != 1:
        raise SystemExit("STOP the files aren't those %s step %s. Here: %s" % ("before" if side == 0 else "after", name, state()))
    return kinds[0], sorted(table[kinds[0]][name]), next((HERE / "patches" / kinds[0]).glob(name + "-*.patch"))


def state():
    names = lambda side: ", ".join("%s (%s)" % (n, k) for k, n in rows(side)[0]) or "none"
    return "next can be %s; last done %s%s" % (names(0), names(1), "; NOT COMMITTED, see git status" if git("diff", "HEAD", "--name-only") else "")


def folder():
    if not os.environ.get("LOOM_STEP"):
        raise SystemExit("STOP set LOOM_STEP to a folder outside the repository")
    out = Path(os.environ["LOOM_STEP"]).resolve()
    if out == REPO or REPO in out.parents:
        raise SystemExit("STOP LOOM_STEP lies inside the repository")
    out.mkdir(parents=True, exist_ok=True)
    return out


def toolchain():
    if WINDOWS and not (os.environ.get("LOOM_OCAML_TOOLCHAIN") and Path(os.environ["LOOM_OCAML_TOOLCHAIN"]).is_dir()):
        raise SystemExit("STOP LOOM_OCAML_TOOLCHAIN doesn't name a folder")


def build(out, kind, first):
    """Exit 1 is right for the first build of a step, and only with these words: its image has no pin yet."""
    if WINDOWS:
        words = [RUNNER, "build", "--toolchain", os.environ["LOOM_OCAML_TOOLCHAIN"], "--out", str(out), *(["--probe"] if kind == "probe" else [])]
        p = subprocess.run([sys.executable, "-B", *words], cwd=REPO, capture_output=True, text=True, errors="replace")
        if p.returncode and not (first and p.returncode == 1 and "built evaluator differs from the %s reference" % kind in p.stderr):
            raise SystemExit("STOP build %s: %s" % (kind, p.stderr[-2000:]))
        receipt = json.loads((out / "build.json").read_bytes()); image = out / "evaluator.exe"
        if receipt["profile"] != kind or not receipt["matches_reference_sources"] or receipt["executable"]["sha256"] != sha256(image.read_bytes()).hexdigest():
            raise SystemExit("STOP %s isn't the receipt of a %s build of these sources" % (out / "build.json", kind))
        return image
    p = subprocess.run([sys.executable, "-B", str(HERE / "tools/build.py"), str(REPO), str(out), kind], capture_output=True, text=True)
    if p.returncode or (out / "warnings.txt").read_text():
        raise SystemExit("STOP build %s: %s" % (kind, p.stderr[-2000:] or (out / "warnings.txt").read_text()[:2000]))
    return out / "ref"


def pin(images):
    """Writes the two images into run.py, and the digest of run.py into stream_reference.py. Other bytes stay."""
    text = (REPO / RUNNER).read_bytes().decode("utf-8")
    for kind, image in images.items():
        data = image.read_bytes()
        text, n = re.subn(IMAGE % kind, lambda m: '%s(%d, "%s"),' % (m[1], len(data), sha256(data).hexdigest()), text)
        if n != 1:
            raise SystemExit("STOP run.py has %d rows for the %s image" % (n, kind))
    (REPO / RUNNER).write_bytes(text.encode("utf-8"))
    other, n = re.subn(r'(?m)^RUNNER_SHA256 = "[0-9a-f]{64}"', 'RUNNER_SHA256 = "%s"' % sha256(text.encode("utf-8")).hexdigest(), (REPO / PIN).read_bytes().decode("utf-8"))
    if n != 1:
        raise SystemExit("STOP stream_reference.py has %d rows for run.py" % n)
    (REPO / PIN).write_bytes(other.encode("utf-8"))


def tests(work, images, old):
    """name, command, what its last line must be (None: exit 0 is enough)"""
    py, no = [sys.executable, "-B"], [sys.executable, "-I", "-B"]
    digest = {k: sha256(i.read_bytes()).hexdigest() for k, i in images.items()}
    yield "kept test", [*no, "reference/ocaml/tests/kept.py", str(images["regular"])], "PASS"
    for kind, flags, end in (("regular", [], "PASS"), ("regular", ["renamed"], "PASS, renamed"), ("probe", ["--probe"], "PASS, probe"), ("probe", ["--probe", "renamed"], "PASS, probe, renamed")):
        yield "edition 3, %s" % end, [*no, SET, "evaluator", str(images[kind]), digest[kind], *flags], end
    for flags, note in (([], ""), (["--renamed"], ", renamed")):
        yield "edition 4%s" % note, [*py, SET4, "--set", "large", *flags, "--cmd", '"%s" {key} {observer} program-stdin {bytes}' % images["regular"].as_posix()], "Every run is a match"
    yield "edition 4, probe", [*py, SET4, "--set", "large", "--cmd", '"%s" {key} {observer} program-stdin {bytes}' % images["probe"].as_posix()], "Every run is a match"
    if WINDOWS:
        names = subprocess.run([*py, "-c", "import sys; sys.path.insert(0, 'reference/ocaml'); import run; print(*run.SUITES)"], cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
        for kind in images:
            for name in names:
                yield "suite %s, %s" % (name, kind), [*py, RUNNER, "run", "--build", str(images[kind].parent), "--out", str(work / ("%s-%s" % (kind, name))), "--suite", name], None
        yield "check_pins", [*py, "compiler/check_pins.py"], None
        yield "source gate", [*py, "reference/ocaml/tools/source-gate/source_gate.py", "--sources", str(images["probe"].parent), "--base", str(old), "--ocaml-root", os.environ["LOOM_OCAML_TOOLCHAIN"]], None
    else:
        for kind in images:
            yield "13 suites, %s" % kind, [*py, str(HERE / "tools/suites.py"), ".", str(images[kind]), kind], "PASS: 13 suites, 936 runs, 0 suites differ"


def attempt(name):
    kind, files, patch = place(name, 0)
    if git("status", "--porcelain"):
        raise SystemExit("STOP the tree isn't clean: git status")
    out = folder(); old = out / "base-probe"; number = 1
    while (work := out / ("%s-%s-%d" % (kind, name, number))).exists():
        number += 1
    if WINDOWS and (not (old / "build.json").is_file() or not json.loads((old / "build.json").read_bytes()).get("matches_reference_executable")):
        raise SystemExit("STOP first: python step.py base")
    toolchain(); work.mkdir(); began = time.monotonic()
    if not WINDOWS:
        print("REHEARSAL: no check_pins, no source gate, images of another system. Never for main", flush=True)
    (out / ("tried-" + name)).write_text(git("rev-parse", "HEAD"))              # "undo" takes back only what a "try" on this commit has made
    git("apply", "--index", str(patch)); print("applied", patch.name, flush=True)
    if place(name, 1)[0] != kind or git("diff", "--cached", "--check"):
        raise SystemExit("STOP the patch gave other files than it should")
    images = {k: build(work / k, k, True) for k in ("regular", "probe")}
    pin(images); print("pinned", *(sha256(i.read_bytes()).hexdigest()[:16] for i in images.values()), flush=True)
    if WINDOWS:
        images = {k: build(work / (k + "2"), k, False) for k in images}; print("built again, the same images", flush=True)
    git("add", RUNNER, PIN)
    (out / ("passed-" + git("write-tree"))).unlink(missing_ok=True)              # an earlier pass of the same content doesn't count

    def one(row):
        label, command, end = row
        p = subprocess.run(command, cwd=REPO, capture_output=True, env=dict(os.environ, PYTHONUTF8="1"))
        said = p.stdout.decode("utf-8", "replace"); lines = said.split("\n"); last = next((l.strip() for l in reversed(lines) if l.strip()), "")
        (work / (re.sub(r"[^a-z0-9]+", "-", label.lower()) + ".log")).write_bytes(p.stdout + p.stderr)
        return label, p.returncode == 0 and (end is None or last == end or label.startswith("edition 4") and last.endswith(end)), last[:200] if p.returncode == 0 else "exit %d %s" % (p.returncode, (p.stderr.decode("utf-8", "replace").strip() or last)[-300:])
    failed = 0
    with ThreadPoolExecutor(1 if WINDOWS else 2) as pool:
        for label, good, last in pool.map(one, list(tests(work, images, old))):
            failed += not good; print("  %-6s %s%s" % ("ok" if good else "FAILED", label, "" if good else ": " + last), flush=True)
    if git("diff", "--name-only") or set(git("diff", "--cached", "--name-only").split()) - {*files, RUNNER, PIN}:
        raise SystemExit("STOP the tests changed the tree")
    if failed:
        raise SystemExit("STOP %d failed. Nothing can be committed. Logs: %s. Back: python step.py undo %s" % (failed, work, name))
    (out / ("passed-" + git("write-tree"))).write_text(name + " " + git("rev-parse", "HEAD"))
    print("PASSED step %s in %d s. Next: python step.py commit %s" % (name, time.monotonic() - began, name))


def commit(name):
    kind, files, patch = place(name, 1)
    mark = folder() / ("passed-" + git("write-tree"))
    if git("diff", "--name-only") or not mark.is_file() or mark.read_text() != name + " " + git("rev-parse", "HEAD") or not git("diff", "--cached", "--name-only"):
        raise SystemExit("STOP this content didn't pass on this commit: undo %s, then try %s" % (name, name))
    git("commit", "-q", "-F", str(HERE / "messages" / (patch.stem + ".txt"))); print("committed step", name, git("rev-parse", "HEAD"))


def undo(name):
    """Whatever "try" changed for this step goes back to HEAD. Files that no step touches are left alone and named."""
    mark = folder() / ("tried-" + name)
    if not mark.is_file() or mark.read_text() != git("rev-parse", "HEAD"):
        raise SystemExit("STOP no try of step %s was made on this commit. Nothing was taken back" % name)
    ours = {f for steps in json.loads((HERE / "files.json").read_bytes()).values() for f in steps.get(name, {})} | {RUNNER, PIN}
    changed = set(git("diff", "HEAD", "--name-only").splitlines()); table = json.loads((HERE / "files.json").read_bytes())
    if changed - ours:
        raise SystemExit("STOP files that step %s doesn't touch are changed: %s. Nothing was taken back" % (name, ", ".join(sorted(changed - ours))))
    known = {f: {d for steps in table.values() for d in steps.get(name, {}).get(f, [])} for f in ours}
    digest = lambda text: re.sub(r'(?m)^RUNNER_SHA256 = "[0-9a-f]{64}"', "", text).strip()
    other = [f for f in changed & ours if (f != PIN and plain(f) not in known[f]) or (f == PIN and digest((REPO / f).read_bytes().decode()) != digest(git("show", "HEAD:" + PIN).replace("\r\n", "\n")))]
    if other:
        raise SystemExit("STOP somebody else changed %s. Nothing was taken back" % ", ".join(sorted(other)))
    if not changed & ours:
        raise SystemExit("STOP nothing of step %s is uncommitted. A committed step goes back with git revert, see INSTALL.md" % name)
    git("restore", "--source=HEAD", "--staged", "--worktree", "--", *sorted(changed & ours)); mark.unlink(); print("back at", git("rev-parse", "--short", "HEAD"), git("status", "--porcelain") or "and clean")


def base():
    toolchain(); out = folder() / "base-probe"
    if out.exists():
        raise SystemExit("STOP there is one already: %s. If its build broke off, delete it" % out)
    if "1" not in [n for _, n in rows(0)[0]]:
        raise SystemExit("STOP this isn't the tree before step 1")
    build(out, "probe", False); print("built main's probe image")


if __name__ == "__main__":
    if not (REPO / RUNNER).is_file():
        raise SystemExit("STOP run this in the root of the repository")
    words = sys.argv[1:]; sys.stdout.reconfigure(errors="backslashreplace"); sys.stderr.reconfigure(errors="backslashreplace")
    if words == ["base"]: base()
    elif words == ["state"]: print(state())
    elif len(words) == 2 and words[0] in ("try", "commit", "undo") and words[1] in ("1", "2", "3", "4"): dict(**{"try": attempt}, commit=commit, undo=undo)[words[0]](words[1])
    else: raise SystemExit(__doc__)
