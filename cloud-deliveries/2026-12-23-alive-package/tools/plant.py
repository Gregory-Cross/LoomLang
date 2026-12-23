"""python3 -B plant.py TREE WORK [names] : each fault alone in a copy of the merged evaluator, built, and compared on drawn programs.
A fault that no comparison sees would mean that the comparison is blind there."""
import os, pathlib, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw

HERE = pathlib.Path(__file__).resolve().parent
RELEASE = '''Core.stop view; releases := [released]; fragment "Release" ["pair",released];
             refuse "LiveCheck" "live" (Some Nat.zero)'''
SHORT = 'if ((* guard Natural b8-measured-short *)cost'
FAULTS = {   # name: (phase or place, [(text, text put in its place), ...])
    "division, Quote: one step too many": [("(Nat.of_int (2*b+3))", "(Nat.of_int (2*b+4))")],
    "division, WorkCheck: exactly enough is refused": [("fst before(* end guard *)) then check_work true", "fst before(* end guard *)) then check_work (plan.route <> B8.Funded || not (Nat.equal work (fst before)))")],
    "division, WorkHold: kept at a refusal by L": [(RELEASE, 'Core.stop view;\n             refuse "LiveCheck" "live" (Some Nat.zero)')],
    "division, SizePass: L isn't told of the remainder": [("(match live_check cost with", "(match live_check (Nat.of_int (3 + measured.B8.qwidth)) with")],
    "division, ConstructionCheck: L comes before it": [(SHORT, '(match live_check cost with true, _ -> () | _, fields -> fragment "LiveCheck" fields; let released = pair (Core.outstanding a) in Core.stop view; releases := [released]; fragment "Release" ["pair",released]; refuse "LiveCheck" "live" (Some Nat.zero));\n        ' + SHORT)],
    "division, LiveCheck: left out": [("(match live_check cost with", "(match true, [] with")],
    "division, FullHold: a stop there forgets the largest": [("        let saved = !fragments in\n", "        let saved = !fragments in\n        if plan.route = B8.Funded then largest := Nat.zero;\n")],
    "division, Stage: the two widths exchanged": [("Some [|qr;rr|]", "Some [|fst qr,snd rr;fst rr,snd qr|]")],
    "division, Commit: the tuple counts its parts too": [("embody w.count name own children", "embody w.count name cost children")],
    "division, short: no LiveCheck": [("match live_check c with", "match (if plan.route = B8.Short then true, [] else live_check c) with")],
    "a part that dies with its whole stays counted": [("owners.alive <- Nat.sub_trunc owners.alive b.cost;", "if b.parent = 0 then owners.alive <- Nat.sub_trunc owners.alive b.cost;")],
    "the same value in two places counts once": [("| u::_ -> count (n+1) u.older", "| u::_ -> count (match u.older with v::_ when v.held_name = u.held_name -> n | _ -> n+1) u.older")],
    "a jump asks": [("if limited && not (Hashtbl.mem jumps (env.d.name, occurrence))", "if limited")],
    "a call that returns stays open": [("calls := !calls - opened;", "")],
    "the arguments count as kept": [("then 1 + kept (List.length completed) else 0", "then 1 + kept 1 else 0")],
    "one cell too many passes": [("Nat.compare amount limit <= 0", "Nat.compare amount (Nat.add limit Nat.one) <= 0")],
    "sum, product, shift: no LiveCheck": [("(match live_check construction with", "(match true, [] with")],
    "a call by rules refused by L is said to stop at WorkCheck": [('(if axis = "live" then "LiveCheck" else "WorkCheck")', '"WorkCheck"')],
    "equal numbers twice in the list": [("match Hashtbl.find_opt by_content key with", "match (match key with `Natural _ -> None | _ -> Hashtbl.find_opt by_content key) with")],
}


def one(job):
    name, tree, work, k = job
    d = pathlib.Path(work) / f"f{k}"
    shutil.copytree(pathlib.Path(tree) / "reference/ocaml", d / "t/reference/ocaml")
    p = d / "t/reference/ocaml/src/program.ml"
    t = p.read_text(encoding="utf-8")
    for a, b in FAULTS[name]:
        if t.count(a) != 1: return name, f"NOT PLANTED: the text stands {t.count(a)} times"
        t = t.replace(a, b)
    p.write_text(t, encoding="utf-8", newline="")
    b = subprocess.run([sys.executable, "-B", str(HERE / "build.py"), str(d / "t"), str(d / "b")], capture_output=True, text=True)
    if b.returncode: return name, "NOT BUILT: " + (b.stdout + b.stderr)[-300:]
    bad, tally = draw.main(str(d / "b/evaluator"), 50000, 250, 1, quiet=True)
    return name, f"SEEN after {tally['runs']} runs, program {bad[0][0]}: {bad[0][1][:170]}" if bad else f"NOT SEEN in {tally['runs']} runs"


if __name__ == "__main__":
    names = sys.argv[3:] or list(FAULTS)
    with ProcessPoolExecutor(4) as pool:
        for name, r in pool.map(one, [(n, *sys.argv[1:3], list(FAULTS).index(n)) for n in names]): print(f"{name}\n    {r}", flush=True)
