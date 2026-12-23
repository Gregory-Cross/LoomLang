"""Fourth independent patch: map written binder spelling to the exact in-scope list.
Persistent map; original list retained for B8 memo key and probe path.
"""
import pathlib,sys,difflib
q=pathlib.Path(sys.argv[1]);base=(q/'inputs/reference/ocaml/src/program.ml').read_text()
def one(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a))
 return s.replace(a,b)
def change(s):
 s=one(s,"let rec pattern_variables = function","module Scope_names = Map.Make(String)\n\nlet rec pattern_variables = function")
 s=one(s,"    let active = Hashtbl.create 8 and checked = Hashtbl.create 16 in\n    let rec walk scope occurrence =","""    let active = Hashtbl.create 8 and checked = Hashtbl.create 16 in
    let extend binder (written, names) =
      let name = spelling binder in
      let prior = Option.value (Scope_names.find_opt name names) ~default:[] in
      binder :: written, Scope_names.add name (binder :: prior) names in
    let scope_of binders =
      List.fold_right extend binders ([], Scope_names.empty) in
    let rec walk scope occurrence =""")
 s=one(s,"Hashtbl.mem checked (occurrence,scope)","Hashtbl.mem checked (occurrence,fst scope)")
 s=one(s,"Hashtbl.replace checked (occurrence,scope) ()","Hashtbl.replace checked (occurrence,fst scope) ()")
 a="""(match List.sort_uniq compare (List.filter_map (fun binder -> if (let _loom_ord4_76739_0 = (spelling binder) in
                                                             let _loom_ord4_76739_1 = (written) in
                                                             (_loom_ord4_76739_0) = (_loom_ord4_76739_1)) then Some binder else None) scope) with"""
 b="""(match List.sort_uniq compare
          (Option.value (Scope_names.find_opt written (snd scope)) ~default:[]) with"""
 s=one(s,a,b)
 s=one(s,"walk (Let_of (d.name, occurrence) :: scope) body","walk (extend (Let_of (d.name, occurrence)) scope) body")
 s=one(s,"walk (Counter_of (d.name, occurrence) :: Accumulator_of (d.name, occurrence) :: scope) body","walk (extend (Counter_of (d.name, occurrence)) (extend (Accumulator_of (d.name, occurrence)) scope)) body")
 s=one(s,"walk (Branch_of (d.name, occurrence, position) :: scope) body","walk (extend (Branch_of (d.name, occurrence, position)) scope) body")
 s=one(s,"walk (List.map (fun p -> Parameter_of (d.name, p)) d.parameters) root","walk (scope_of (List.map (fun p -> Parameter_of (d.name, p)) d.parameters)) root")
 s=one(s,"          walk (_loom_ord4_80671_0)\n           (_loom_ord4_80671_1)","          walk (scope_of _loom_ord4_80671_0)\n           (_loom_ord4_80671_1)")
 return s
def emit(n,s):
 p=q/n/'reference/ocaml/src';p.mkdir(parents=True,exist_ok=True);(p/'program.ml').write_text(s)
 (q/'delivery'/f'{n}.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),s.splitlines(True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml')))
emit('index-scope',change(base))
emit('index-combined4',change((q/'index-combined/reference/ocaml/src/program.ml').read_text()))
