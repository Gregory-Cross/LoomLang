"""Separate experimental instrumentation of bound regular staged code.
No semantics changed; exact raw stream identity required for interpretation."""
import pathlib,sys,shutil,hashlib,json
base=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir()
for p in base.iterdir():
 if p.suffix in ('.ml','.mli'):shutil.copyfile(p,out/p.name)
def replace(s,a,b):assert s.count(a)==1,a;return s.replace(a,b)
nat=(out/'nat.ml').read_text()
prefix='''let sample_calls = Array.make 3 0
let sample_cpu = Array.make 3 0.
let sample i f x y =
  let t = Sys.time () in
  let z = f x y in
  sample_calls.(i) <- sample_calls.(i)+1;
  sample_cpu.(i) <- sample_cpu.(i)+. (Sys.time () -. t);
  z
let () = at_exit (fun () -> Array.iteri (fun i t -> Printf.eprintf "sample_nat_%d %d %.9f\\n" i sample_calls.(i) t) sample_cpu)
'''
# Wrap before downstream callers; sub internals include compare, overlap intentional.
nat=prefix+nat
nat=replace(nat,'let compare (x : t)', 'let compare_raw (x : t)')
nat=replace(nat,'let equal x y =','let compare = sample 0 compare_raw\nlet equal x y =')
nat=replace(nat,'let add (x : t)', 'let add_raw (x : t)')
nat=replace(nat,'let sub_trunc (x : t)','let add = sample 1 add_raw\nlet sub_raw (x : t)')
nat=replace(nat,'(* The binary digits of a machine int n > 0. *)','let sub_trunc = sample 2 sub_raw\n\n(* The binary digits of a machine int n > 0. *)')
(out/'nat.ml').write_text(nat)
p=(out/'program.ml').read_text()
prefix='''let sample_calls = Array.make 4 0
let sample_cpu = Array.make 4 0.
let sample i f x =
  let t = Sys.time () in
  let z = f x in
  sample_calls.(i) <- sample_calls.(i)+1;
  sample_cpu.(i) <- sample_cpu.(i)+. (Sys.time () -. t);
  z
let () = at_exit (fun () -> Array.iteri (fun i t -> Printf.eprintf "sample_program_%d %d %.9f\\n" i sample_calls.(i) t) sample_cpu)
'''
p=prefix+p
p=replace(p,'let serialize buffer record =','let serialize_raw buffer record =')
p=replace(p,'let deliver chan bytes =','let serialize buffer = sample 0 (serialize_raw buffer)\nlet deliver_raw chan bytes =')
p=replace(p,'let busy = ref false','let deliver chan = sample 1 (deliver_raw chan)\nlet busy = ref false')
p=replace(p,'let reference_json = function','let reference_json_raw = function')
p=replace(p,"(* What a value's header says, and the value itself:","let reference_json = sample 2 reference_json_raw\n\n(* What a value's header says, and the value itself:")
p=replace(p,'  let fresh_name () =','  let fresh_name_raw () =')
p=replace(p,'  let stage_action action =','  let fresh_name () = sample 3 fresh_name_raw () in\n  let stage_action action =')
(out/'program.ml').write_text(p)
print(json.dumps([{'name':x,'source_sha256':hashlib.sha256((base/x).read_bytes()).hexdigest(),'instrumented_sha256':hashlib.sha256((out/x).read_bytes()).hexdigest()}for x in ('nat.ml','program.ml')],indent=2))
