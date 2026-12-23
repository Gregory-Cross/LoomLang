"""Which starts notice which planted fault of the C runtime or of the printed C text?
python3 cfaults.py STARTS.jsonl OUT.json [--only TEXT ..] [--mode production|development] [--check-memory]

mutants.json has the faults. Each is an edit of one file of compiler/m2: runtime/* is a change of the runtime, machine/* of the emitter, so that it prints other text.
OUT.json: {id: {"built", "kills": [BATCH/START ..], "timeouts": n}}. A start is a kill if exit or stdout differs from the unchanged image's for one of the two
observers. A fault that doesn't build has "built": false and "error", and is no kill. `timeouts` counts runs without an answer in 5 s; the unchanged image answered
them, so their starts are kills too. OUT.json.base says which starts were left out: the compiler refuses them, or the unchanged image met a limit or time.
--only: the ids that contain one of the texts.
--check-memory: runs with the address and leak checker of gcc on some starts of each program instead, and reports what it finds. No fault here may have a memory fault."""
import json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import common
from common import OBSERVERS, TREE, WORK, kept, sha
SECONDS = 5
SOFT = ["-std=c11", "-O1", "-w", "-I", str(common.HERE / "shim")] # no warnings: a fault may leave something unused
SHARED = {"a1.h", "a1_nat.h", "a4_nat.h", "live.h", "m1_internal.h", "m1_nat.h", "m1_runtime.h"} # the program's text includes these, so no fault may change them


def edited(mutant):
    """The changed text of the mutant's file. Each `old` stands there exactly once."""
    text = (TREE / "compiler/m2" / mutant["file"]).read_bytes().decode()
    for e in mutant["edits"]:
        n = text.count(e["old"])
        if n != 1: raise RuntimeError(f"`old` occurs {n} times: {e['old'][:80]!r}")
        text = text.replace(e["old"], e["new"])
    return text.encode()


def changed_tree(mutant):
    """A folder like compiler/m2 with the one file changed. The files are copies, or links to folders that no fault touches."""
    text = edited(mutant)

    def make(t):
        m = t / "m2"; m.mkdir()
        for name in ("runtime", "machine"): shutil.copytree(TREE / "compiler/m2" / name, m / name)
        for name in ("editions", "frozen", "integration"): (m / name).symlink_to(TREE / "compiler/m2" / name)
        (m / mutant["file"]).write_bytes(text); return m
    return kept(WORK / "trees" / sha(mutant["file"].encode() + b"\0" + text)[:24], make)


def library(units, extra=()):
    """The runtime as one shared object, with the child's main. The units are compiled apart, and those that didn't change are shared."""
    headers = {n: b for n, b in units.items() if n.endswith(".h")}
    named = sha(repr(sorted(headers.items())).encode() + repr(extra).encode())

    def unit(name, text):
        def make(t):
            for n, b in headers.items(): (t / n).write_bytes(b)
            (t / name).write_bytes(text); common.gcc(*SOFT, *extra, "-fPIC", "-I", t, "-c", t / name, "-o", t / "x"); return t / "x"
        return kept(WORK / "units" / (sha(named.encode() + name.encode() + text)[:32] + ".o"), make)
    objects = [unit(n, b) for n, b in sorted(units.items()) if n.endswith(".c")] + [unit("shim.c", (common.HERE / "shim/shim.c").read_bytes())]

    def link(t): (t / "l").mkdir(); common.gcc(*extra, "-shared", *objects, "-o", t / "l/libloom.so"); return t / "l"
    return kept(WORK / "libraries" / sha(repr([str(o) for o in objects]).encode())[:32], link)


def executable(text, headers, lib, extra=()):
    """The printed program alone. Which runtime it uses is said when it runs."""
    def make(t):
        for n, b in headers.items(): (t / n).write_bytes(b)
        (t / "program.c").write_bytes(text); common.gcc(*SOFT, *extra, "-rdynamic", "-I", t, t / "program.c", "-L", lib, "-lloom", "-o", t / "x"); return t / "x"
    return kept(WORK / "programs" / sha(repr(sorted(headers.items())).encode() + text + repr(extra).encode())[:32], make)


def printer(tree, path, mode):
    """A process of its own prints every program with the emitter of `tree`. -> [text or an error, by the number of the line]"""
    p = subprocess.run([sys.executable, str(common.HERE / "cfaults.py"), "--print", str(tree), str(path), mode], capture_output=True, text=True)
    if p.returncode: raise RuntimeError("the emitter stopped: " + p.stderr[-600:])
    return [json.loads(x) for x in p.stdout.splitlines()]


def print_all(tree, path, mode):
    sys.path[:0] = [str(Path(tree) / "machine")]
    import a1_emit
    for _, raw in common.starts(path):
        try: print(json.dumps(a1_emit.emit(raw, mode, None)[0].decode()))
        except Exception as e: print(json.dumps([f"{type(e).__name__}: {e}"[:200]]))


def main(path, out, only, mode, memory):
    begun = time.time(); say = lambda *a: print(f"{time.time()-begun:6.0f} s ", *a, flush=True)
    mutants = [m for m in json.loads((common.HERE / "mutants.json").read_text()) if not only or any(x in m["id"] for x in only)]
    ids = [m["id"] for m in mutants]
    if len(set(ids)) != len(ids) or not ids: sys.exit("no fault, or one id twice")
    a1_bundle, a1_emit = common.compiler(TREE); documents = common.starts(path); base = None; texts, offers, skipped = {}, {}, {}
    fill = int(mode == "development"); prefix = None
    for key, raw in documents:
        try:
            offers[key] = {o: common.stored(a1_emit.prepare(raw, o)[1]) for o in OBSERVERS}
            units = a1_bundle.bundle(raw, mode, None, fill)[0]
        except Exception as e: skipped[key] = f"the compiler refuses it: {e}"[:200]; offers.pop(key, None); continue
        texts[key] = units.pop("program.c"); prefix = texts[key][:texts[key].index(b'#include "a1.h"')]
        if base is None: base, some = units, raw
        elif base != units: raise RuntimeError("two runtimes in one file of starts") # one profile, so one runtime
    extra = ("-fsanitize=address", "-fno-omit-frame-pointer", "-g") if memory else ()
    headers = {n: b for n, b in base.items() if n in SHARED}; lib = library(base, extra); programs = {}
    if memory: # some starts of each program: the first two and the largest grant's
        by = {}
        for key, t in texts.items(): by.setdefault(t, []).append(key)
        chosen = {k for v in by.values() for k in (*v[:2], *v[-1:])}; texts = {k: t for k, t in texts.items() if k in chosen}
    say(len(texts), "starts,", len(set(texts.values())), "programs,", len(mutants), "faults")

    def make(todo):
        todo = [t for t in dict.fromkeys(todo) if t not in programs]
        with ThreadPoolExecutor(common.JOBS) as ex: programs.update(zip(todo, ex.map(lambda t: executable(t, headers, lib, extra), todo)))
    make(texts.values())
    jobs = lambda which: [(f"{k} {o}", offers[k][o], programs[t], "image") for k, t in which.items() for o in OBSERVERS[:1 if memory else 2]]
    env = lambda l: {"RUN_LIB": str(l), **({"NO_AS": "1"} if memory else {})}
    seconds = 60 if memory else SECONDS; whole = common.run(jobs(texts), seconds, env(lib)); again = common.run(jobs(texts), seconds, env(lib))
    for k in list(texts):
        mine = [(whole[f"{k} {o}"], again[f"{k} {o}"]) for o in OBSERVERS[:1 if memory else 2]]
        why = next((f"the unchanged image: exit {a.exit} {a.err}"[:200] for a, b in mine if a.exit not in ("0", "2")), None) or ("the unchanged image gives two answers" if any((a.exit, a.out) != (b.exit, b.out) for a, b in mine) else None)
        if why: skipped[k] = why; del texts[k]
    say("the unchanged images ran;", len(skipped), "starts left out"); result = {}

    def build(m):
        """(the runtime's folder, {start: changed text}) or an error"""
        try:
            tree = changed_tree(m)
            if m["file"].startswith("runtime/"):
                if Path(m["file"]).name in SHARED: raise RuntimeError("a header of the program's text")
                kept_root = a1_bundle.ROOT; a1_bundle.ROOT = tree
                try: units = a1_bundle.bundle(some, mode, None, fill)[0]
                finally: a1_bundle.ROOT = kept_root
                units.pop("program.c")
                if units == base: raise RuntimeError("the change reaches no unit")
                return units, {}
            new, refused = {}, {}
            for (key, _), text in zip(documents, printer(tree, path, mode)):
                if key not in texts: continue
                if type(text) is list: refused[key] = text[0]; continue
                text = prefix + text.encode()
                if text != texts[key]: new[key] = text
            if refused: raise RuntimeError(f"the changed emitter refuses {len(refused)} starts: " + str(next(iter(refused.items()))))
            return None, new
        except Exception as e: return e, None
    built = [build(m) for m in mutants]; say("the sources of the faults are made")

    def compile_one(b):
        if type(b[0]) is not dict: return b
        try: return library(b[0], extra), {}
        except Exception as e: return e, None
    with ThreadPoolExecutor(common.JOBS) as ex: built = list(ex.map(compile_one, built))
    say("the runtimes are built")
    for m, (at, new) in zip(mutants, built):
        if new is not None and at is None:
            try: make(new.values()); at = lib
            except Exception as e: at, new = e, None
        if new is None: result[m["id"]] = dict(built=False, kills=[], timeouts=0, error=str(at)[:600]); print("NOT BUILT", m["id"], str(at)[:300]); continue
        which = {k: new.get(k, t) for k, t in texts.items() if at is not lib or k in new} # another start has the same image
        ran = common.run(jobs(which), seconds, env(at))
        kills = [k for k in which if any((ran[f"{k} {o}"].exit, ran[f"{k} {o}"].out) != (whole[f"{k} {o}"].exit, whole[f"{k} {o}"].out) for o in OBSERVERS[:1 if memory else 2])]
        result[m["id"]] = dict(built=True, kills=kills, timeouts=sum(r.exit == "T" for r in ran.values()))
        if memory: result[m["id"]] = dict(built=True, runs=len(ran), memory=[[i, r.exit, r.err] for i, r in ran.items() if r.exit in ("99", "T") or r.exit[0] == "S" or "Sanitizer" in r.err],
                                          account=[i for i, r in ran.items() if r.exit == "0" and not (json.loads(r.live)["blocks_allocated"] == json.loads(r.live)["blocks_freed"])])
        elif any(r.exit[0] == "S" for r in ran.values()): result[m["id"]]["signals"] = sum(r.exit[0] == "S" for r in ran.values())
        x = result[m["id"]]; say(m["id"], f"{len(x['kills'])} kills of {len(which)}, {x['timeouts']} timeouts" if not memory else f"{len(x['memory'])} memory faults, {len(x['account'])} open accounts in {x['runs']}", x["memory"][:2] if memory else x.get("signals", ""))
        Path(out).write_text(json.dumps(result, ensure_ascii=False, indent=0) + "\n")
    Path(out).write_text(json.dumps(result, ensure_ascii=False, indent=0) + "\n")
    Path(str(out) + ".base").write_text(json.dumps(dict(starts=str(path), sha256=sha(Path(path).read_bytes()), mode=mode, compared=len(texts), left_out=skipped), ensure_ascii=False, indent=1) + "\n")
    if not memory: say(len(result), "faults;", "not built:", [i for i, x in result.items() if not x["built"]], "missed:", [i for i, x in result.items() if x["built"] and not x["kills"]])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--print"]: print_all(*sys.argv[2:5]); sys.exit()
    import argparse
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("starts", type=Path); p.add_argument("out"); p.add_argument("--only", nargs="+", default=[]); p.add_argument("--mode", choices=common.MODES, default="production")
    p.add_argument("--check-memory", action="store_true"); a = p.parse_args()
    main(a.starts.resolve(), a.out, a.only, a.mode, a.check_memory)
