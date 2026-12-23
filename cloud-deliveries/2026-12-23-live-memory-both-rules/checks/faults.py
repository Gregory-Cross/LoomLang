"""Plants faults in program.ml, one at a time, builds, and compares with the second evaluator.
faults.py scope|last-read SCOPE_TREE LAST_TREE WORK [NAME…]   A fault counts as noticed when a run differs or the evaluator breaks off; the
first seed that shows it is printed. Without a fault the same seeds must be silent. `early` lets go too soon, `late` too late."""
import json, random, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import compare
HERE = Path(__file__).parent
rule, scope, last, work = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
own = scope if rule == "scope" else last
SRC = "reference/ocaml/src/program.ml"
COMMON = [   # name, kind, old, new
 ("limit-strict", "check", "Nat.compare amount limit <= 0", "Nat.compare amount limit < 0"),
 ("growth-left-out", "check", "(Nat.add values (Nat.of_int !rooms)) growth in", "values (Nat.of_int !rooms) in"),
 ("return-keeps-room", "late", "rooms := !rooms - opened;", ""),
 ("operand-call-is-jump", "early", "let env = if Option.is_none whole then env else {env with whole=None} in", ""),
 ("let-hides-jump", "late", "bindings=(label,bound)::env.bindings; whole}", "bindings=(label,bound)::env.bindings}"),
 ("else-hides-jump", "late", "eval { env with whole } body k", "eval env body k"),
 ("room-let", "room", "max (at first) (1 + at body)", "max (at first) (at body)"),
 ("room-rule-variables", "room", "max n (List.length (List.concat_map pattern_variables rule.patterns) + at rule.body)", "max n (at rule.body)"),
 ("room-waiting", "room", "waiting + 1, max n (waiting + at child)", "waiting + 1, max n (at child)"),
 ("subject-never-ends", "late", "                retire owners u;\n                advance_drop owners in", "                () in"),
 ("dead-still-counted", "late", "owners.alive <- Nat.sub_trunc owners.alive b.cost;", ""),
 ("read-makes-no-holder", "early", "Acquire (name,id,_) -> retain owners id 1; acquire", "Acquire (name,id,_) -> acquire"),
 ("equal-tuples-share", "names", "if limited then false, fresh_name () else Index.intern", "if false then false, fresh_name () else Index.intern"),
]
SCOPE = [("jump-keeps-old", "late", "if Option.is_some jump then begin", "if false then begin"),
         ("branch-hides-jump", "late", "(binder, Selected (payload, evidence)) :: env.bindings; whole }", "(binder, Selected (payload, evidence)) :: env.bindings }")]
ONLY = "    if limited then match Hashtbl.find_opt (ends env.d) key with"
def only(test): return (ONLY, f"    if limited && ({test}) then match Hashtbl.find_opt (ends env.d) key with")
IS_LET = '(match site_node env.d (if fst key="" then List.hd (List.map fst env.d.sites) else fst key) with Let _ -> fst key<>"" | _ -> false)'
IS_READ = IS_LET.replace("Let _", "Local _")
# for the scope rule these take the program of the last read and let it release at one kind of place only
FROM_LAST = [("ends-at-last-read-everywhere", "early", ONLY, ONLY), ("ends-when-never-read-let", "early", *only(IS_LET)),
             ("ends-at-read", "early", *only(IS_READ)), ("ends-at-selection", "early", *only('fst key<>"" && snd key<>None')),
             ("ends-at-start-of-body", "early", *only('fst key=""'))]
LAST = [
 ("no-end-at-read", "late", *only("not " + IS_READ)), ("no-end-at-let", "late", *only("not " + IS_LET)),
 ("no-end-at-selection", "late", *only('fst key="" || snd key=None')), ("no-end-at-start", "late", *only('fst key<>""')),
 ("outside-subject-ends-nothing", "late", "add (occurrence, None) count (lazy (descending all));", ""),
 ("rule-parameters-stay", "late", "List.init below (fun n -> -1 - n)", "[]"),
 ("shared-child-first-run", "early", "if limited && first = second then List.length env.bindings else env.keep", "env.keep"),
 ("outer-keep-forgotten", "early", "if limited && first = second then List.length env.bindings else env.keep", "if limited && first = second then List.length env.bindings else min_int"),
 ("later-sibling-ignored", "early", "if l = r then between else walk scope count l between", "if l = r then between else (ignore (walk scope count l after); between)"),
 ("body-ignored-by-initializer", "early", "walk scope count first before", "(ignore before; walk scope count first after)"),
 ("branches-ignored-by-subject", "early", "walk scope count subject (needed, both, both_size)", "(ignore (needed, both, both_size); walk scope count subject after)"),
 ("after-analysis-ignored", "early", "let after = needed, Depths.empty, 0 in", "let after = Depths.empty, Depths.empty, 0 in ignore needed;"),
 ("one-depth-off", "early", "| Plain root -> body (\"\", None) (List.map (fun p -> Parameter_of (d.name, p)) d.parameters) 0 root", "| Plain root -> body (\"\", None) (List.rev_map (fun p -> Parameter_of (d.name, p)) d.parameters) 0 root"),
]
def variants():
    for f in COMMON: yield (*f, own)
    if rule == "scope":
        for f in SCOPE: yield (*f, scope)
        for f in FROM_LAST: yield (*f, last)
    else:
        for f in LAST: yield (*f, last)


def one(f):
    name, kind, old, new, tree = f; text = (tree / SRC).read_text(encoding="utf-8")
    if name != "none" and text.count(old) != 1: return name, kind, f"NOT PLANTED: {text.count(old)} places"
    d = work / f"{rule}-{name}"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(tree / "reference", d / "tree/reference")
    (d / "tree" / SRC).write_text(text.replace(old, new) if old else text, encoding="utf-8")
    p = subprocess.run([sys.executable, "-B", str(HERE / "build.py"), str(d / "tree"), str(d / "b")], capture_output=True, text=True)
    if p.returncode: return name, kind, "NOT BUILT " + p.stdout[-300:]
    q = subprocess.run([sys.executable, "-B", str(HERE / "compare.py"), str(d / "b/evaluator"), str(HERE.parent / "second" / rule), "0", "160", "1", "first"], capture_output=True, text=True)
    return name, kind, ("silent" if q.returncode == 0 else "NOTICED at " + next(l for l in q.stdout.splitlines() if l.startswith("   ("))[4:90] if q.returncode == 1 and q.stdout else "CHECK BROKE " + q.stderr[-200:])


if __name__ == "__main__":
    todo = [("none", "-", "", "", own)] + list(variants())
    if sys.argv[5:]: todo = [t for t in todo if t[0] in sys.argv[5:]]
    silent = 0
    with ThreadPoolExecutor(4) as pool:
        for name, kind, said in pool.map(one, todo):
            silent += name != "none" and not said.startswith("NOTICED"); print(f"{name:30} {kind:6} {said}", flush=True)
    print(f"{len(todo) - ('none' in [t[0] for t in todo])} faults, not noticed: {silent}")
