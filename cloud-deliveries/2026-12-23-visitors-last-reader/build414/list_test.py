#!/usr/bin/env python3
"""Do the replacements for two functions of List, which OCaml 4.14 lacks, give what the OCaml manual says?
The text is taken out of the script that uses it. usage: python3 list_test.py SCRIPT.py [--plant]
--plant spoils the text in five ways, one at a time: each must be noticed."""
import pathlib, re, subprocess, sys, tempfile
text = re.search(r'"""(module List = struct.*?end)\n"""', pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"), re.S)[1]
TEST = r"""
open Compat
let bad = ref 0
let check what ok = if not ok then (incr bad; print_endline ("wrong: " ^ what))
(* every list of up to 5 numbers from 0 to 2, against a definition by counting *)
let rec lists n = if n = 0 then [[]] else [] :: List.concat_map (fun r -> [0::r; 1::r; 2::r]) (lists (n-1))
let () = List.iter (fun l ->
  let a = Array.of_list l in let n = Array.length a in
  List.iter (fun (name, f) ->
    let want = ref None in for i = n-1 downto 0 do if f a.(i) then want := Some i done;   (* the least i *)
    let seen = ref [] in let got = List.find_index (fun x -> seen := x :: !seen; f x) l in
    check ("find_index " ^ name) (got = !want);
    let upto = match !want with None -> n | Some i -> i + 1 in                          (* asks in order, and stops at the first *)
    check ("find_index asks " ^ name) (List.rev !seen = Array.to_list (Array.sub a 0 upto)))
    ["=0", (fun x -> x = 0); "=2", (fun x -> x = 2); ">0", (fun x -> x > 0); "never", (fun _ -> false); "always", (fun _ -> true)];
  let g i x = if (i + x) mod 2 = 0 then Some (10*i + x) else None in
  let want = ref [] in for i = n-1 downto 0 do match g i a.(i) with Some y -> want := y :: !want | None -> () done;
  let calls = ref [] in let got = List.filter_mapi (fun i x -> calls := i :: !calls; g i x) l in
  check "filter_mapi" (got = !want); check "filter_mapi order" (List.rev !calls = List.init n Fun.id)) (lists 5)
let () = check "long" (List.find_index (fun x -> x = 299999) (List.init 300000 Fun.id) = Some 299999)
let () = if !bad = 0 then print_endline "as the manual says" else exit 1
"""
def run(t):
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d); (p / "compat.ml").write_text(t); (p / "t.ml").write_text(TEST)
        c = subprocess.run(["ocamlopt", "-w", "-a", "-o", "t", "compat.ml", "t.ml"], cwd=p, capture_output=True, text=True)
        if c.returncode: return False, "does not compile: " + c.stderr[:300]
        try: r = subprocess.run(["./t"], cwd=p, capture_output=True, text=True, timeout=20)
        except subprocess.TimeoutExpired: return False, "no end"
        return r.returncode == 0, r.stdout.splitlines()[0] if r.stdout else r.stderr[:80]
ok, said = run(text); print("as written:", said)
if "--plant" in sys.argv:
    for a, b in ((" in go 0 l\n", " in go 1 l\n"), ("then Some i", "then Some (i+1)"), ("if f x then Some i else", "if not (f x) then Some i else"), ("go (i", "go (0*i"), ("[] -> None", "[] -> Some i")):
        assert a in text or a == " in go 0 l\n", a
        spoilt = text.replace(a, b, 1); assert spoilt != text, a
        o, s = run(spoilt); print("planted", repr(b.strip()), "->", "NOT NOTICED" if o else "noticed: " + s); ok = ok and not o
sys.exit(0 if ok else 1)
