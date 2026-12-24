"""plant.py SCRATCH: five faults of my own in the evaluator after patch 6, one image each (OCaml 5.5.2, pins off)."""
import sys, shutil, subprocess, pathlib, concurrent.futures as cf
S = pathlib.Path(sys.argv[1])
F = {"A-index-forgets-names-that-start-alike": ("program.ml", "By_name.of_seq (List.to_seq sites)", "By_name.of_seq (Seq.map (fun (k, n) -> (if String.length k > 300 then String.sub k 0 300 else k), n) (List.to_seq sites))"),
 "B-find-the-nearest-name": ("program.ml", "By_name.find_opt (_loom_ord4_59029_0) (_loom_ord4_59029_1)", "Option.map snd (By_name.find_last_opt (fun k -> String.compare k _loom_ord4_59029_0 <= 0) _loom_ord4_59029_1)"),
 "C-every-fourth-payment-stays": ("core.ml", "(if a.strict_stop then [] else before.ledger.reversed_entries)", "(match before.ledger.reversed_entries with _ :: t when a.strict_stop && List.length t land 3 <> 3 && Hashtbl.hash (Nat.to_decimal next_w) land 3 <> 0 -> t | l -> l)"),
 "D-index-not-renewed": ("program.ml", "{ d with sites; site_index = index_sites sites }", "{ d with sites }"),
 "E-a-table-of-2048-sites": ("program.ml", "By_name.of_seq (List.to_seq sites)", "By_name.of_seq (Seq.take 2048 (List.to_seq sites))"),
 "F-message-names-every-old-profile": ("program.ml", 'if tuple_name <> "" && rows tuple_name = [] then', 'if tuple_name <> "a3b-pair" && tuple_name <> "" then'),
 "G-limb-lost": ("nat.ml", "((high lsl base_bits) lor low)", "((high lsl base_bits) lxor (low land (base - 1)) lor (high lsr 29))")}
def one(n):
    f, a, b = F[n]; t = S/"pl"/n; shutil.rmtree(t, ignore_errors=True); shutil.copytree(S/"two/reference/ocaml", t/"reference/ocaml"); p = t/"reference/ocaml/src"/f; s = p.read_text(encoding="utf-8"); assert s.count(a) == 1, n; p.write_text(s.replace(a, b), encoding="utf-8")
    shutil.rmtree(S/"img"/n[:1], ignore_errors=True); q = subprocess.run([sys.executable, "-B", str(S/"p2/tools/bld.py"), str(t), str(S/"img"/n[:1]), "regular", "loose"], capture_output=True, text=True); return n, (q.stdout + q.stderr[-300:]).strip()
with cf.ThreadPoolExecutor(2) as ex: [print(*x) for x in ex.map(one, F)]
