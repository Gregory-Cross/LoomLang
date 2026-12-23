"""Plants faults in the patched program.ml, builds each and lets compare.py look. Every fault must be noticed.
faults.py PATCHED_REPO WORK_FOLDER   (the pins of the copy are not renewed: the build is made with --unlocked)"""
import re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE, repo, work = Path(__file__).resolve().parent, Path(sys.argv[1]), Path(sys.argv[2])
FAULTS = {
    "limit reached counts as exceeded": ("let affordable = Nat.compare amount limit <= 0 in", "let affordable = Nat.compare amount limit < 0 in"),
    "the dead stay counted": ("owners.alive <- Nat.sub_trunc owners.alive b.cost;", ""),
    "every value costs one": ("prepare_owners paid (snd q) w;", "prepare_owners paid (if snd q = Nat.zero then Nat.zero else Nat.one) w;"),
    "a jump keeps the old bindings": ("if Option.is_some jump then begin", "if false then begin"),
    "a jump opens a room": ("if limited && Option.is_none jump then room callee", "if limited then room callee"),
    "a return closes no room": ("rooms := !rooms - opened;", ""),
    "a call in an operand is taken for a jump": ("{env with whole=None} in", "env in"),
    "room: a let binding has no place": ("| Let (first, body) -> max (at first) (1 + at body)", "| Let (first, body) -> max (at first) (at body)"),
    "room: a branch binding has no place": ("max n (1 + at body))", "max n (at body))"),
    "room: waiting operands have no place": ("max n (waiting + at child)", "max n (at child)"),
    "room: the else is forgotten": ("| Some body -> at body))", "| Some _ -> 1))"),
    "room: rule variables have no place": ("List.length (List.concat_map pattern_variables rule.patterns) + at rule.body", "at rule.body"),
    "numbers share names": ("let found = if limited then None else", "let found ="),
    "tuples and cases share names": ("if limited then false, fresh_name () else Index.intern index key ~fresh:fresh_name", "Index.intern index key ~fresh:fresh_name"),
    "answers of compare share names": ("if limited then false,fresh () else Index.intern", "Index.intern"),
    "length shares names": ("(if limited then None else identify numbers key)", "(identify numbers key)"),
    "compare isn't checked": ("match live_check c with", "match live_check Nat.zero with"),
    "calls aren't checked": ("(if pair_check then qc else opened)", "(if pair_check then qc else Nat.zero)"),
    "L refuses before C": ("        if construction_ok then\n          match live_check", "        if construction_ok || (pair_check && limited && not (fst (live_check qc))) then\n          match live_check"),
    "a missing L is an ample L": ("(not (live s.profile) || List.mem_assoc \"L\" s.grant)", "true"),
    "largest is the last": ("if Nat.compare !pending_amount !largest > 0 then largest", "if Nat.compare !pending_amount Nat.zero > 0 then largest"),
    "the unreached line says WorkCheck": ('str (if axis = "live" then "LiveCheck" else "WorkCheck"); "selection"', 'str "WorkCheck"; "selection"'),
    "the refusal says PairCheck": ('let phase = if axis = "live" then "LiveCheck" else if', 'let phase = if'),
    "the work hold isn't shown as released": ('''~deficits:(Nat.zero,Some Nat.zero)
           ~reached:[work_only] ~released:[released]''', '''~deficits:(Nat.zero,Some Nat.zero)
           ~reached:[work_only] ~released:[]'''),
}


def look(item):
    n, (name, (a, b)) = item
    copy = work / f"fault{n}"
    for old in (copy, work / f"bin{n}"): shutil.rmtree(old, ignore_errors=True)
    shutil.copytree(repo / "reference", copy / "reference")
    p = copy / "reference/ocaml/src/program.ml"
    t = p.read_bytes().decode()
    assert t.count(a) == 1, (name, t.count(a))
    p.write_bytes(t.replace(a, b).encode())
    q = subprocess.run([sys.executable, "-B", HERE / "build.py", work / f"bin{n}", copy, "--unlocked"], capture_output=True, text=True)
    if q.returncode: return name, "NOT BUILT", q.stderr[-500:]
    q = subprocess.run([sys.executable, "-B", HERE / "compare.py", work / f"bin{n}/evaluator", "--programs", "150", "--quiet"], capture_output=True, text=True)
    shutil.rmtree(copy)
    return name, "noticed" if q.returncode == 1 else "NOT NOTICED", (q.stdout or q.stderr).strip().split("\n")[-1][:160]


if __name__ == "__main__":
    items = {"(no fault)": ("let limited = live s.profile in", "let limited = live s.profile in"), **FAULTS}
    ok = True
    with ThreadPoolExecutor(2) as pool:
        for name, state, said in pool.map(look, enumerate(items.items())):
            print(f"{state:12} {name}: {said}", flush=True)
            ok &= state == ("NOT NOTICED" if name == "(no fault)" else "noticed")
    sys.exit(not ok)
