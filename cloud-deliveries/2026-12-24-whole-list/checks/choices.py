#!/usr/bin/env python3
"""Every allowed choice of answers, without a new clone for each:  python -B choices.py CLONE_WITHOUT CLONE_WITH_ALL

The two clones come from apply.py, one with the series alone, one with --yes all. Each file that a question touches is put together for each choice of the
questions that matter to it, and looked at: no mark left over, JSON and Python can be read, the shelf's catalogue names files that are there with their digests, every link leads
somewhere, and each owner's patch touches files that nothing else of the owner's touches. Prints how much was looked at; exit 1 at any fault."""
import ast, functools, hashlib, json, posixpath, re, subprocess, sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import apply

NONE, ALL = map(Path, sys.argv[1:3])
plan = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))
parts, pages = plan["parts"], plan["pages"]
bad = []


def fault(*words):
    bad.append(" ".join(map(str, words)))


def choices():
    found = [frozenset()]
    for x, p in parts.items():
        found += [c | {x} for c in found if set(p["needs"]) <= c]
    return found


every = choices()
own = {}                                         # file: the one question that brings it
for x, p in parts.items():
    if p["sha256"]:
        for f in re.findall(r"(?m)^diff --git a/(.*) b/.*$", (HERE / "owner" / (p["name"] + ".patch")).read_text(encoding="utf-8")):
            if f in own or f in pages:
                fault("two steps touch", f)
            own[f] = x
names = lambda d: set(subprocess.run(["git", "ls-files", "-z"], cwd=d, stdout=subprocess.PIPE, check=True).stdout.decode("utf-8").split("\0")) - {""}
fixed = {f for f in names(ALL) if f not in own and f not in pages}
for f in fixed | names(NONE):
    if f not in own and f not in pages and ((NONE / f).exists() != (ALL / f).exists() or (NONE / f).read_bytes() != (ALL / f).read_bytes()):
        fault("changed by no step:", f)
asks = lambda f: frozenset(pages[f]["asks"]) if f in pages else frozenset({own[f]} if f in own else ())


@functools.lru_cache(None)
def at(f, yes):                                  # the bytes of a file for these answers, or None
    if f in pages:
        return apply.page(f, yes)
    p = (ALL if f in fixed or yes else NONE) / f
    return p.read_bytes() if p.exists() else None


@functools.lru_cache(None)
def some(which):                                 # what the allowed choices look like on these questions
    return list({c & which for c in every})


states = 0
for f in [*pages, *own]:
    for y in some(asks(f)):
        states += 1
        raw = at(f, y)
        if raw is None:
            continue
        if f in pages and hashlib.sha256(raw).hexdigest()[:16] != pages[f]["is"][apply.relevant(plan, f, y)]:
            fault(f, sorted(y), "isn't as in plan.json")
        text = raw.decode("utf-8") if f.endswith((".md", ".py", ".json", ".js", ".mjs", ".html")) else ""
        if "⟦" in text or "⟧" in text:
            fault(f, sorted(y), "has a mark left over")
        try:
            json.loads(text) if f.endswith(".json") else ast.parse(text) if f.endswith(".py") else None
        except (ValueError, SyntaxError) as e:
            fault(f, sorted(y), "can't be read:", e)

rows = 0                                         # the shelf
cat, run = "examples/catalogue.json", "examples/run.py"
for y in some(asks(cat) | asks(run) | frozenset({"3", "9", "21", "22", "23", "24", "25"})):
    c = at(cat, y & asks(cat))
    if f"CAT_SHA = '{hashlib.sha256(c).hexdigest()}'" not in at(run, y & asks(run)).decode("utf-8"):
        fault("run.py doesn't have the catalogue's digest", sorted(y))
    kinds = set(re.findall(r"kind ?== ?'(\w+)'", at(run, y & asks(run)).decode("utf-8")))
    for r in json.loads(c):
        for file, key in (("program.json", "program_sha256"), ("answers.json", "answers_sha256")):
            rows += 1
            f = f"examples/{r['name']}/{file}"
            b = at(f, y & asks(f))
            if b is None or hashlib.sha256(b).hexdigest() != r[key]:
                fault("the catalogue is wrong about", f, sorted(y))
        if r["kind"] in ("bits", "inequalities", "refutation", "squares") and r["kind"] not in kinds:
            fault("run.py doesn't know the kind", r["kind"], sorted(y))
    shown = {posixpath.normpath(posixpath.join("examples", u)) for f in ("examples/README.md", "examples/ALL.md") if (b := at(f, y & asks(f)))
             for u in re.findall(r"\]\((\d\d-[^)]*)\)", b.decode("utf-8"))}
    there = {f"examples/{r['name'].split('/')[0]}/README.md" for r in json.loads(c)}
    if shown != there:
        fault("the shelf's pages and its catalogue name different programs:", sorted(shown ^ there), sorted(y))


def heading(h):                                  # GitHub's name for it
    return re.sub(r"[^\w\- ]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h.strip()).lower().replace("`", "")).replace(" ", "-")


@functools.lru_cache(None)
def read(raw):
    t = re.sub(r"(?ms)^(```|~~~).*?^\1", "", raw.decode("utf-8"))
    return [u for u in re.findall(r"\]\(([^)\s]+)\)", t) if not re.match(r"\w+:", u)], {heading(h) for h in re.findall(r"(?m)^#+ (.*)$", t)}


links, folders = 0, {posixpath.dirname(f) for f in fixed}
folders |= {"/".join(d.split("/")[:i]) for d in folders for i in range(1, d.count("/") + 1)}
for f in [x for x in [*fixed, *own, *pages] if x.endswith(".md") and x.startswith(("README", "docs/start/", "examples/", "playground/", "reference/lean/"))]:
    for y in some(asks(f)):
        for u in read(at(f, y))[0] if at(f, y) else ():
            to, _, h = u.partition("#")
            to = posixpath.normpath(posixpath.join(posixpath.dirname(f), unquote(to))) if to else f
            for z in some(asks(f) | asks(to)):
                if z & asks(f) != y:
                    continue
                links += 1
                b = at(to, z & asks(to)) if to in fixed or to in own or to in pages else b"" if to in folders or any(x.startswith(to + "/") and at(x, z & asks(x)) for x in [*own, *pages]) else None
                if b is None or h and to.endswith(".md") and h not in read(b)[1] and re.sub(r"-\d+$", "", h) not in read(b)[1]:
                    fault(f, "leads to", u, "which isn't there with", sorted(z, key=int))
print(f"{len(every)} allowed choices: {states} states of {len(pages) + len(own)} files, {rows} rows of the shelf, {links} links; {len(bad)} faults")
print("\n".join(sorted(set(bad))[:40]))
sys.exit(1 if bad else 0)
