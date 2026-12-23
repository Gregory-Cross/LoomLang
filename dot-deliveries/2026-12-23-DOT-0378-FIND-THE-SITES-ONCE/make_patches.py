"""Independent source transformations from exact base; all replacements unique or fail."""
import pathlib,sys,difflib
q=pathlib.Path(sys.argv[1]);base=(q/'inputs/reference/ocaml/src/program.ml').read_text()
D=q/'delivery'
def one(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a))
 return s.replace(a,b)
def index_sites(s):
 s=one(s,"type ('b, 'c) definition = {","(* Lookup cache only. Lists remain the written order and own all diagnostics. *)\nlet first_index entries =\n  let table = Hashtbl.create (List.length entries) in\n  List.iter (fun (key,value) ->\n    if not (Hashtbl.mem table key) then Hashtbl.add table key value) entries;\n  table\n\ntype ('b, 'c) definition = {")
 s=one(s,"  sites : (string * ('b, 'c) node) list;","  sites : (string * ('b, 'c) node) list;\n  site_index : (string, ('b, 'c) node) Hashtbl.t;")
 s=one(s,"      sites = (_loom_order_42845_1) })","      sites = (_loom_order_42845_1);\n      site_index = first_index _loom_order_42845_1 })")
 s=one(s,"List.assoc_opt (_loom_ord4_59029_0) (_loom_ord4_59029_1)) with","Hashtbl.find_opt d.site_index _loom_ord4_59029_0) with")
 s=one(s,"{d with sites=List.filter (fun (site,_) -> Hashtbl.mem seen site) d.sites}","let sites = List.filter (fun (site,_) -> Hashtbl.mem seen site) d.sites in\n      {d with sites; site_index = first_index sites}")
 s=one(s,"    { d with sites =\n        List.map","    let sites =\n        List.map")
 s=one(s,"          d.sites })\n    s.definitions","          d.sites in\n    { d with sites; site_index = first_index sites })\n    s.definitions")
 return s
def index_definitions(s):
 # decode full original record before deriving the indexes, preserving field evaluation order.
 s=one(s,"  definitions : ('b, 'c) definition list;","  definitions : ('b, 'c) definition list;\n  definition_array : ('b, 'c) definition array;\n  definition_positions : (string,int) Hashtbl.t;")
 s=one(s,"  { intervention; reading; statement;","  let decoded = { intervention; reading; statement;")
 s=one(s,"    definitions = List.map definition (fields (member \"definitions\" program));\n    selection }","    definitions = List.map definition (fields (member \"definitions\" program));\n    definition_array = [||];\n    definition_positions = Hashtbl.create 0;\n    selection } in\n  let definition_array = Array.of_list decoded.definitions in\n  let definition_positions = Hashtbl.create (Array.length definition_array) in\n  Array.iteri (fun position d ->\n    if not (Hashtbl.mem definition_positions d.name) then Hashtbl.add definition_positions d.name position) definition_array;\n  {decoded with definition_array; definition_positions}")
 start=s.index('let find_definition s name =');end=s.index('\n(* The place of a definition',start)
 s=s[:start]+'''let find_definition s name =
  match Hashtbl.find_opt s.definition_positions name with
  | Some position -> s.definition_array.(position)
  | None -> fail (definition_path name) "unknown definition %s" name
'''+s[end:]
 s=one(s,"let definition_at s callee = List.nth s.definitions callee.position","let definition_at s callee = s.definition_array.(callee.position)")
 s=one(s,"Hashtbl.replace targets occurrence (place_of s.definitions found);","Hashtbl.replace targets occurrence (Hashtbl.find s.definition_positions found.name);")
 s=one(s,"let callee_of d = { position = place_of definitions d; label = d.name } in","let callee_of d = { position = Hashtbl.find s.definition_positions d.name; label = d.name } in")
 s=one(s,"{ s with definitions; first_callee = Some (callee_of entry); selected_callee; written_selection } end","{ s with definitions; definition_array = Array.of_list definitions;\n    first_callee = Some (callee_of entry); selected_callee; written_selection } end")
 return s
def index_distinct(s):
 # Keep historical guard comparison sequence in probe. No enumeration.
 a='''let rec distinct_at operation = function
  | [] -> true
  | x :: rest ->
      not (List.exists (fun other -> ((* guard Text $operation *)x (* compare *)=(* with *) other(* end guard *))) rest)
      && distinct_at operation rest'''
 b='''let distinct_at operation entries =
  if Probe_switch.enabled then begin
    let rec old = function
      | [] -> true
      | x :: rest ->
          not (List.exists (fun other -> ((* guard Text $operation *)x (* compare *)=(* with *) other(* end guard *))) rest)
          && old rest
    in old entries
  end else begin
    let seen = Hashtbl.create (List.length entries) in
    List.for_all (fun x ->
      if Hashtbl.mem seen x then false
      else (Hashtbl.add seen x (); true)) entries
  end'''
 return one(s,a,b)
def emit(n,s):
 p=q/n/'reference/ocaml/src';p.mkdir(parents=True,exist_ok=True);(p/'program.ml').write_text(s)
 D.joinpath(n+'.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),s.splitlines(True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml')))
 return s
emit('index-sites',index_sites(base))
emit('index-defs',index_definitions(base))
emit('index-distinct',index_distinct(base))
p=index_distinct(index_definitions(index_sites(base)));emit('index-combined',p)
