"""Fifth independent patch: ordered branch list plus first-match Nat map;
single written-order duplicate pass. Nat.compare/equal as existing source.
"""
import pathlib,sys,difflib
q=pathlib.Path(sys.argv[1]);base=(q/'inputs/reference/ocaml/src/program.ml').read_text()
def one(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a))
 return s.replace(a,b)
def change(s):
 s=one(s,"module Branch_map : sig","module Branch_numbers = Map.Make(struct type t = Nat.t let compare = Nat.compare end)\n\nmodule Branch_map : sig")
 s=one(s,"  type t = (int * Nat.t * string) list\n  let prepare","""  type t = {
    written : (int * Nat.t * string) list;
    by_number : (int * string) Branch_numbers.t;
  }
  let prepare""")
 s=one(s,"(* end probe only *)    map\n  let entries map = map\n  let rec find map alternative =\n    match map with\n    | [] -> None\n    | (position, number, body) :: rest ->\n      if Nat.equal number alternative then Some (position, body) else find rest alternative","""(* end probe only *)
    let by_number = List.fold_left (fun index (position, number, body) ->
      if Branch_numbers.mem number index then index
      else Branch_numbers.add number (position,body) index)
      Branch_numbers.empty map in
    { written = map; by_number }
  let entries map = map.written
  let find map alternative = Branch_numbers.find_opt alternative map.by_number""")
 a=s.index("          let repeated =\n            List.filter_map (fun (position, alternative, _) ->")
 b=s.index("          (match resolution with",a)
 old=s[a:b]
 # new branch checks use same original report function and exact order; original probe didn't emit comparisons on these unmarked operations.
 new="""          let repeated =
            let seen = ref Branch_numbers.empty in
            List.filter_map (fun (position, alternative, _) ->
              if Branch_numbers.mem alternative !seen then
                Some (at "duplicate-branch-number" (position, alternative))
              else (seen := Branch_numbers.add alternative () !seen; None))
              numbered
          in
"""
 s=s[:a]+new+s[b:]
 return s
def emit(n,s):
 p=q/n/'reference/ocaml/src';p.mkdir(parents=True,exist_ok=True);(p/'program.ml').write_text(s)
 (q/'delivery'/f'{n}.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),s.splitlines(True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml')))
emit('index-branches',change(base))
emit('index-combined5',change((q/'index-combined4/reference/ocaml/src/program.ml').read_text()))
