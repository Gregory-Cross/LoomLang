#!/usr/bin/env python3
"""mutants.py TREE BUILD WORK: plants one fault at a time in the evaluator's own reader and counts, for two collections of documents, how many answers change:
(1) the documents of the repository's sets, (2) those of unusual.py. A fault that a collection doesn't notice is a way in which the readers could differ there unseen.
BUILD is a folder made by linux-quickstart.py. The faults are planted in a copy of it."""
import json, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
tree, build, work = (Path(x).resolve() for x in sys.argv[1:4]); work.mkdir(exist_ok=True)
FAULTS = [
 ("a leading zero is taken", "json_in.ml", "if text.[start] = '0' && !pos < n", "if false && text.[start] = '0' && !pos < n"),
 ("DEL is taken for a control byte", "json_in.ml", "if byte < 0x20 then", "if byte < 0x20 || byte = 0x7f then"),
 ("a member twice is taken", "json_in.ml", "if Hashtbl.mem seen name then", "if false && Hashtbl.mem seen name then"),
 ("a surrogate is taken", "json_in.ml", "(if lead = 0xed then 0x9f else 0xbf)", "0xbf"),
 ("a form feed is a space", "json_in.ml", "' ' | '\\t' | '\\n' | '\\r' -> true", "' ' | '\\t' | '\\n' | '\\r' | '\\012' -> true"),
 ("what follows the document is passed over", "json_in.ml", 'if !pos <> n then fail [] "trailing bytes"', 'if false then fail [] "trailing bytes"'),
 ("digits: a high zero is taken", "program.ml", "NONCANONICAL", None),
 ("declarations aren't sorted by name", "program.ml", "(if e3_mode then List.stable_sort (fun (x,_) (y,_) -> String.compare x y) declarations else declarations)", "declarations"),
 ("the built-in choices in another order", "program.ml", 'let builtins = ["option", Nat.of_int 2; "order", Nat.of_int 3; "truth", Nat.of_int 2]', 'let builtins = ["option", Nat.of_int 2; "truth", Nat.of_int 2; "order", Nat.of_int 3]'),
]
order = [l for l in subprocess.run([sys.executable, "-c", f"import runpy; print(*runpy.run_path(r'{tree}/reference/ocaml/run.py')['MODULES'])"], capture_output=True, text=True, check=True).stdout.split()]
def make(name, file, old, new):
    d = work / re.sub(r"\W+", "-", name)
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(build, d); p = d / file; s = p.read_text()
    if old == "NONCANONICAL":
        i = s.index('"noncanonical high zero"'); a = s.rindex("if ", 0, i); assert i - a < 400; s = s[:a] + "if false && " + s[a + 3:]
    else:
        assert s.count(old) == 1, (name, s.count(old)); s = s.replace(old, new)
    p.write_text(s)
    for m in order:
        if (d / (m + ".mli")).exists(): subprocess.run(["ocamlopt", "-open", "Compat", "-c", m + ".mli"], cwd=d, check=True, capture_output=True)
        r = subprocess.run(["ocamlopt", "-open", "Compat", "-c", m + ".ml"], cwd=d, capture_output=True, text=True)
        if r.returncode: raise SystemExit(name + ": " + r.stderr[-600:])
    subprocess.run(["ocamlopt", "-o", "evaluator", "compat.cmx", *(m + ".cmx" for m in order)], cwd=d, check=True, capture_output=True)
    return d / "evaluator"
def ask(program, raw):
    try: d = json.loads(raw); key = f'{d["batch"]}/{d["start"]}'
    except Exception: key = "x/x"
    p = subprocess.run([str(program), key, "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    return p.returncode, p.stdout
def frames(p):
    b, i = p.read_bytes(), 0
    while i < len(b):
        j = b.index(b"\n", i); n = int(b[i:j]); yield b[j + 1:j + 1 + n]; i = j + n + 2
sys.argv = ["unusual.py", str(tree), "none"]
text = (Path(__file__).parent / "unusual.py").read_text().split("def lean_says")[0]
space = {"__name__": "docs"}; exec(compile(text, "unusual.py", "exec"), space)
unusual = [r for _, r in space["DOCS"]]
sets = [r for r in frames(work / "sets") if len(r) < 100_000] if (work / "sets").exists() else []
with ThreadPoolExecutor(4) as ex:
    base = {n: list(ex.map(lambda r: ask(build / "evaluator", r), l)) for n, l in (("sets", sets), ("unusual", unusual))}
    print(f"{len(sets)} documents of the sets, {len(unusual)} unusual ones")
    built = list(ex.map(lambda f: make(*f), FAULTS))
    for (name, *_), e in zip(FAULTS, built):
        got = {n: sum(a != b for a, b in zip(base[n], ex.map(lambda r: ask(e, r), l))) for n, l in (("sets", sets), ("unusual", unusual))}
        print(f"{name}: sets {got['sets']}, unusual {got['unusual']}", flush=True)
