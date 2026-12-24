"""Plants one fault in a copy of TREE and asks the stored tests.  python3 -B plant.py TREE WORK [NAME...]
Prints for each: does it compile, how many of the 434 documents of edition 3 and of the 13 suites see it, and what the kept test says."""
import concurrent.futures as cf, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
P, J, N, C = ("reference/ocaml/src/" + n for n in ("program.ml", "json.ml", "nat.ml", "core.ml"))
FAULTS = {
 "slot-beyond-6-is-the-one-before": (P, "    List.nth (read values (* probe only *)phase \"slot\" (* end probe only *)reference(* probe only *) position(* end probe only *)).slots (position - 1)",
                             "    let slots = (read values (* probe only *)phase \"slot\" (* end probe only *)reference(* probe only *) position(* end probe only *)).slots in List.nth slots (if List.length slots > 6 && position > 1 then position - 2 else position - 1)"),
 "ledger-drops-the-older-starts-too": (C, "(if a.strict_stop then [] else before.ledger.reversed_entries)", "[]"),
 "ledger-keeps-all": (C, "(if a.strict_stop then [] else before.ledger.reversed_entries)", "before.ledger.reversed_entries"),
 "quote-is-not-escaped": (J, "      | '\"' -> piece i; Buffer.add_string b \"\\\\\\\"\"\n", ""),
 "backslash-is-not-escaped": (J, "      | '\\\\' -> piece i; Buffer.add_string b \"\\\\\\\\\"\n", ""),
 "byte-31-is-not-escaped": (J, "< 0x20", "< 0x1f"),
 "escape-in-capitals": (J, "%04x", "%04X"),
 "letter-after-an-escape-is-lost": (J, "from := upto + 1", "from := if upto = 0 then 1 else upto + 2"),
 "byte-127-is-escaped": (J, "c when Char.code c < 0x20", "c when Char.code c < 0x20 || c = '\\127'"),
 "zeros-inside-a-long-number-are-lost": (N, "%09d", "%d"),
 "two-limbs-exchanged": (N, "[|low; high|]", "[|high; low|]"),
 "low-limb-is-lost-beyond-2^59": (N, "(high lsl base_bits) lor low", "if high lsr 29 = 1 then high lsl base_bits else (high lsl base_bits) lor low"),
 "sites-by-hash": (P, "let index_sites sites = Hashtbl.of_seq (List.to_seq sites)", "let index_sites sites = let t = Hashtbl.create 9 in List.iter (fun (k,v) -> let k = string_of_int (Hashtbl.hash k) in if not (Hashtbl.mem t k) then Hashtbl.add t k v) sites; t",
                   "Hashtbl.find_opt (_loom_ord4_59029_1) (_loom_ord4_59029_0)", "Hashtbl.find_opt (_loom_ord4_59029_1) (string_of_int (Hashtbl.hash _loom_ord4_59029_0))"),
 "sites-by-their-first-8-bytes": (P, "let index_sites sites = Hashtbl.of_seq (List.to_seq sites)", "let cut k = if String.length k > 8 then String.sub k 0 8 else k\nlet index_sites sites = let t = Hashtbl.create 9 in List.iter (fun (k,v) -> if not (Hashtbl.mem t (cut k)) then Hashtbl.add t (cut k) v) sites; t",
                   "Hashtbl.find_opt (_loom_ord4_59029_1) (_loom_ord4_59029_0)", "Hashtbl.find_opt (_loom_ord4_59029_1) (cut _loom_ord4_59029_0)"),
 "sites-without-regard-to-capitals": (P, "let index_sites sites = Hashtbl.of_seq (List.to_seq sites)", "let index_sites sites = Hashtbl.of_seq (List.to_seq (List.concat_map (fun (k,v) -> [String.lowercase_ascii k,v; k,v]) sites))",
                   "Hashtbl.find_opt (_loom_ord4_59029_1) (_loom_ord4_59029_0)", "(match Hashtbl.find_opt (_loom_ord4_59029_1) (_loom_ord4_59029_0) with None -> Hashtbl.find_opt (_loom_ord4_59029_1) (String.lowercase_ascii _loom_ord4_59029_0) | x -> x)"),
 "place-with-the-two-escapes-exchanged": (P, "      | '~' -> Buffer.add_string escaped \"~0\"\n      | '/' -> Buffer.add_string escaped \"~1\"\n      | c -> Buffer.add_char escaped c) key;\n    parent", "      | '~' -> Buffer.add_string escaped \"~1\"\n      | '/' -> Buffer.add_string escaped \"~0\"\n      | c -> Buffer.add_char escaped c) key;\n    parent"),
 "faults-of-the-reserved-roots-counted-one-short": (P, "if !reserved_total > walk_bound then\n            fail", "if !reserved_total >= walk_bound then\n            fail"),
 "unknown-profile-is-not-named": (P, "\"program: \" ^ m ^ !unknown_profile", "\"program: \" ^ m"),
 "known-profile-is-called-unknown": (P, "if tuple_name <> \"\" && rows tuple_name = [] then", "if tuple_name <> \"\" then"),
}


def one(tree, work, name):
    path, *pairs = FAULTS[name]; folder = work / name; shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree(tree / "reference", folder / "t/reference"); file = folder / "t" / path; s = file.read_bytes().decode()
    for was, now in zip(pairs[::2], pairs[1::2]):
        if s.count(was) != 1:
            return name, "NOT PLANTED: %d times %r" % (s.count(was), was[:60])
        s = s.replace(was, now)
    file.write_bytes(s.encode())
    run = lambda *a: subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
    r = run("-B", HERE / "build.py", folder / "t", folder / "b", "regular", "loose")
    if r.returncode:
        return name, "doesn't compile: " + r.stderr[-200:]
    ref = folder / "b/ref"; said = []
    r = run("-I", "-B", tree / "compiler/m2/editions/E3/tests/run.py", "evaluator", ref, "-")
    said.append("edition 3: " + next((l.split(", ")[2] for l in r.stdout.splitlines() if "documents in the set" in l), r.stdout[-200:]))
    r = run("-B", HERE / "suites.py", tree, ref, "regular"); said.append("suites: " + r.stdout.strip().splitlines()[-1].split(", ")[-1])
    kept = tree / "reference/ocaml/tests/kept.py"
    if kept.exists():
        r = run("-I", "-B", kept, ref); lines = [l for l in r.stdout.splitlines() if l.startswith("FAILED")]
        said.append("kept: %s %s" % (r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr[-200:], [l[7:90] for l in lines[:3]]))
    return name, "; ".join(said)


if __name__ == "__main__":
    tree, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    with cf.ThreadPoolExecutor(3) as pool:
        for name, said in pool.map(lambda n: one(tree, work, n), sys.argv[3:] or FAULTS):
            print("%-50s %s" % (name, said), flush=True)
