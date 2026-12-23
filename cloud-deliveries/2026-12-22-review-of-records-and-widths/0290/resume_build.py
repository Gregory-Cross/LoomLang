"""Build an evaluator that can save its whole live state at a boundary between two evaluation steps and can
begin from such a file in a new process. For the question "can the evaluator resume at a checkpoint, and how
large is the state". The rules, prices and record texts of program.ml are not touched; only where the run
begins, and one save call at the top of `eval`.

usage: PATH=OCAML/bin:$PATH python3 -B resume_build.py REPOSITORY FRESH_FOLDER [--forget NAME]
  --forget NAME (see `wrong` below) plants a fault: the restored state lacks that part (control)
  SAVE_AT=n SAVE_TO=file evaluator KEY OBSERVER program-stdin LEN   saves at the n-th entry of eval (from 0)
  RESUME=file evaluator                                             prints the rest of the stream
  COUNT=1 ...                                                       prints the number of entries on standard error
The file is OCaml's Marshal image with closures: bound to this one executable, so it is NOT a proposal for a
wire; it is a proof that the cut state is finite and enough, and an upper bound of its size."""
import importlib.util, pathlib, subprocess, sys
repo, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
forget = sys.argv[sys.argv.index("--forget") + 1] if "--forget" in sys.argv else None
spec = importlib.util.spec_from_file_location("ref_run", repo / "reference/ocaml/run.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
out.mkdir()
names = R.stage_sources(out, False, R.lock_entries(R.SOURCE_LOCK + R.SWITCH_LOCKS["regular"], 18))
p = out / "program.ml"; t = p.read_text(encoding="utf-8")
def sub(old, new, count=1):
    global t
    assert t.count(old) == count, (t.count(old), old)
    t = t.replace(old, new)
# 1. all output to standard output, so that no channel is part of the state
sub("let run s guard_calls call_plans observer out =\n", """let save_count = ref 0
let save_point (rest : unit -> unit) =
  let n = !save_count in incr save_count;
  match Sys.getenv_opt "SAVE_AT" with
  | Some x when int_of_string x = n ->
      let c = open_out_bin (Sys.getenv "SAVE_TO") in
      Marshal.to_channel c rest [Marshal.Closures]; close_out c;
      flush stdout; exit 7
  | _ -> ()
let run s guard_calls call_plans observer _out =
  let out = () in
  let restart : ((unit -> unit) -> unit) ref = ref (fun _ -> assert false) in
""")
sub("let deliver chan bytes =\n  try output_string chan bytes; flush chan", "let deliver () bytes =\n  let chan = stdout in\n  try output_string chan bytes; flush chan")
sub("deliver out (Buffer.contents b) else output_string out (Buffer.contents b)", "deliver () (Buffer.contents b) else output_string stdout (Buffer.contents b)")
sub("let emit out record =", "let emit () record =")
sub("      emit out refused;\n", "      ignore out; emit () refused;\n", 1 if t.count("      emit out refused;\n") == 1 else 2)
# 2. an extension constructor loses its address in a saved image; there is only one, so no test is needed
sub("| Core.Empty -> seed | Core.Published (E3 w) -> w\n    | _ -> invalid_arg \"foreign root\" in",
    "| Core.Empty -> seed | Core.Published p -> (Obj.obj (Obj.field (Obj.repr p) 1) : snapshot) in")
# 3. the save point and the restart
wrong = {None: "()",
    "visits": "Hashtbl.reset visits", "analysis-visits": "Option.iter Hashtbl.reset analysis_counts",
    "activation": "(current ()).activation_id <- 0", "formed-counter": "(current ()).number <- 0",
    "commit-count": "(current ()).count <- 0", "sample": "(current ()).selected <- None",
    "primitive-frames": "primitive_frames := []", "subjects": "pending_subjects := []",
    "holders": "(current ()).owners.top <- []",
    "producer": "producer := None",
    **{"ledger-" + n: f"Obj.set_field (Obj.field (Obj.field (Obj.repr a) 1) 1) {i} ({v})"       # Core.settled, by position
       for i, (n, v) in enumerate([("remaining", "Obj.repr grant"), ("total", "Obj.repr zero"), ("latest", "Obj.repr zero"), ("entries", "Obj.repr 0")])}}[forget]

sub("  let rec eval env occurrence (k : obtained -> unit) : unit =\n",
    f"  let rec eval env occurrence (k : obtained -> unit) : unit =\n    save_point (let r = !restart in fun () -> r (fun () -> {wrong}; go env occurrence k)); go env occurrence k\n  and go env occurrence (k : obtained -> unit) : unit =\n")
a = t.index("  let execute () =\n  let result =\n    try\n") ; b = t.index("      let final = ref None in\n      eval { activation = first; d = entry;", a)
c = t.index("      (match !final with\n", b)
pre, call = t[a + len("  let execute () =\n  let result =\n    try\n"):b], t[b + len("      let final = ref None in\n"):c]
assert call.rstrip().endswith(";")
t = t[:a] + "  let final = ref None in\n  let entry_body () =\n" + pre + call.rstrip()[:-1] + "\n  in\n  let execute body =\n  let result =\n    try\n      body ();\n" + t[c:]
sub("  try execute (); finish ~ordered:true\n  with exn -> failed exn\n",
    "  restart := (fun body -> try execute body; finish ~ordered:true with exn -> failed exn);\n  !restart entry_body\n")
p.write_text(t, encoding="utf-8")
d = out / "driver.ml"; x = d.read_text(encoding="utf-8")
x = """let () = match Sys.getenv_opt "RESUME" with
  | Some f -> let c = open_in_bin f in
      let rest : unit -> unit = Marshal.from_channel c in close_in c;
      Program.strict_output := true; rest (); exit 0
  | None -> ()
let () = if Sys.getenv_opt "COUNT" <> None then at_exit (fun () -> prerr_endline ("entries " ^ string_of_int !Program.save_count))
""" + x
d.write_text(x, encoding="utf-8")
i = out / "program.mli"; y = i.read_text(encoding="utf-8")
if "strict_output" not in y: y += "\nval strict_output : bool ref\n"
i.write_text(y + "\nval save_count : int ref\n", encoding="utf-8")
edges = R.prerequisites(names, subprocess.run(["ocamldep", "-modules", *names], cwd=out, check=True, capture_output=True, text=True).stdout)
done = set()
while edges:
    ready = sorted(n for n in edges if edges[n] <= done); assert ready
    for n in ready: subprocess.run(["ocamlopt", "-c", "-w", "-a", n], cwd=out, check=True); done.add(n); del edges[n]
subprocess.run(["ocamlopt", "-o", "evaluator", *[m + ".cmx" for m in R.MODULES]], cwd=out, check=True)
print("built", out / "evaluator")
