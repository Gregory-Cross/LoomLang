"""plant.py TREE WORK [NAMES] : fifteen faults of the reviewer in the code that the four steps touch, one image each (OCaml 5.5.2), against the kept test, the set of edition 3 and the 13 suites."""
import concurrent.futures as cf, hashlib, shutil, subprocess, sys
from pathlib import Path
S = Path(__file__).resolve().parents[1]; tree, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); only = sys.argv[3:]
K, J, N, M = "core.ml", "json.ml", "nat.ml", "program.ml"; KEEP = "(if a.strict_stop then [] else before.ledger.reversed_entries)"
F = [
 ("01 the older accounts lose their list, edition 3 keeps it", K, KEEP, "(if a.strict_stop then before.ledger.reversed_entries else [])"),
 ("02 no account keeps more than its last entry", K, KEEP, "[]"),
 ("03 a slow leak: every tenth payment stays", K, KEEP, "(match before.ledger.reversed_entries with _ :: t when a.strict_stop && Hashtbl.hash (Nat.to_decimal next_w) mod 10 <> 0 -> t | l -> l)"),
 ("04 the letter of an escape is written again", J, "from := upto + 1 in", "from := upto in"),
 ("05 the control character 31 goes in as it is", J, "Char.code c < 0x20 -> piece", "Char.code c < 0x1f -> piece"),
 ("06 escapes in capital letters", J, '"\\\\u%04x"', '"\\\\u%04X"'),
 ("07 two names of one object that differ by capitals count as one", J, "String.equal k name", "String.(equal (lowercase_ascii k) (lowercase_ascii name))"),
 ("08 a piece of a long number one digit short", N, '"%09d"', '"%08d"'),
 ("09 numbers of two limbs through floating point", N, "string_of_int ((high lsl base_bits) lor low)", 'Printf.sprintf "%.0f" (float_of_int ((high lsl base_bits) lor low))'),
 ("10 one table for all definitions", M, "let index_sites sites = Hashtbl.of_seq (List.to_seq sites)", "let all_sites : (string, Obj.t) Hashtbl.t = Hashtbl.create 16\nlet index_sites (sites : (string * 'a) list) : (string, 'a) Hashtbl.t = List.iter (fun (k,v) -> Hashtbl.replace all_sites k (Obj.repr v)) sites; (Obj.magic all_sites : (string, 'a) Hashtbl.t)"),
 ("11 the table takes only the first 1,024 sites", M, "Hashtbl.of_seq (List.to_seq sites)", "Hashtbl.of_seq (Seq.take 1024 (List.to_seq sites))"),
 ("12 a missing site is reported at its definition", M, "| None -> (let _loom_ord4_59096_0 = ((site_path d.name occurrence)) in", "| None -> (let _loom_ord4_59096_0 = ((definition_path d.name)) in"),
 ("13 every older profile is called unknown", M, 'if tuple_name <> "" && rows tuple_name = [] then', 'if tuple_name <> "" && not (e3 tuple_name) then'),
 ("14 100,000 reserved faults are already too many", M, "if !reserved_total > walk_bound then", "if !reserved_total >= walk_bound then"),
 ("15 a shared reserved entry counts its faults once", M, "| Some n -> charge true r n", "| Some _ -> ()"),
]
def last(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True); l = [x for x in p.stdout.splitlines() if x.strip()]; return p.returncode, l
def one(f):
    name, file, a, b = f; t = work / name[:2]
    shutil.copytree(tree, t, ignore=shutil.ignore_patterns(".git")); p = t / "reference/ocaml/src" / file; s = p.read_text(encoding="utf-8")
    assert s.count(a) == 1, (name, s.count(a)); p.write_text(s.replace(a, b), encoding="utf-8")
    b = subprocess.run([sys.executable, "-B", str(S / "w/bld.py"), str(t), str(t / "im"), "regular", "55", "loose"], capture_output=True, text=True)
    if b.returncode: return "%s: DOESN'T BUILD %s" % (name, b.stderr[-300:])
    r = str(t / "im/ref"); dg = hashlib.sha256(Path(r).read_bytes()).hexdigest()
    k = last([sys.executable, "-I", "-B", str(tree / "reference/ocaml/tests/kept.py"), r], t); bad = [x for x in k[1] if x.startswith("FAILED ")]
    e = last([sys.executable, "-I", "-B", "compiler/m2/editions/E3/tests/run.py", "evaluator", r, dg], t); q = last([sys.executable, "-B", str(S / "ev/tools/suites.py"), str(tree), r, "regular"], t)
    shutil.rmtree(t)
    return "%-66s kept %-4s E3 %-4s suites %s\n      %s" % (name, "SEEN" if k[0] else "-", "SEEN" if e[0] else "-", "SEEN" if q[0] else "-", bad[0][:150] if bad else "")
work.mkdir(exist_ok=True)
with cf.ThreadPoolExecutor(3) as x: [print(l, flush=True) for l in x.map(one, [f for f in F if not only or f[0][:2] in only])]
