"""R2 diagnostic-only corrections after independent reader: no accepted path changes."""
import pathlib,difflib,json,hashlib
p=pathlib.Path('inputs/reference/ocaml/src/program.ml')
orig=p.read_text();s=pathlib.Path('joined/program.ml').read_text()
def rep(a,b,n=1):
 global s
 assert s.count(a)==n,(a,s.count(a),n)
 s=s.replace(a,b)
# Same diagnostic branch; label already silently selected in decode (tuple_name).
rep('let node ~e3_mode ~tuple_mode ~b11 ~is_b8','let node ~profile_label ~e3_mode ~tuple_mode ~b11 ~is_b8')
rep('node ~e3_mode ~tuple_mode ~b11 ~is_b8','node ~profile_label:tuple_name ~e3_mode ~tuple_mode ~b11 ~is_b8')
rep('| _ -> fail operation.path "unknown B8 primitive; choose divmod or compare" in',
'''| _ ->
            if rows profile_label = [] then
              fail operation.path "unknown primitive on fallback B8 reader for profile %S; check /context/descriptors/profile (a3a-pair, a3b-pair, a2-pair, a2-tuple-pair, b2-pair, b3-pair, b4-pair, b8-pair, b11-pair, b13-pair, a1-add-pair)" profile_label
            else fail operation.path "unknown B8 primitive on the selected reader route; check profile and use divmod or compare" in''')
rep('"expected %d elements, found %d" expected count',
'''"expected %d elements, found %d; %s" expected count
      (match xs with
       | {raw=Json.Str "prim";_}::_ when expected = 3 -> "prim is [tag, operation, [left, right]]"
       | _ -> "check the documented vector shape")''')
rep('"argument count mismatch at %s.%s; match the callee parameter count" (_loom_ord4_77990_1) occurrence',
'''"argument count mismatch at %s.%s: %s expects %d, got %d; match the callee parameter count" (_loom_ord4_77990_1) occurrence target expected count''')
# Lookup original equal label only on existing error branch; already unique class->label before error.
rep('''             if Hashtbl.mem contents descriptor then
               fail (Input.path "/pool" r)
                 (match descriptor with
                  | Written_natural _ -> "two pool references hold one natural: the pool is interned by content"
                  | _ -> "two pool references hold one value: the pool is interned by content");''',
'''             if Hashtbl.mem contents descriptor then begin
               let c = Hashtbl.find contents descriptor in
               let prior = Hashtbl.fold (fun k i found -> if i = c then Some k else found) done_ None in
               fail (Input.path "/pool" r)
                 "duplicate pool content at %S (earlier label %s); keep one reference and redirect uses"
                 r (match prior with Some name -> Printf.sprintf "%S" name | None -> "not identified")
             end;''')
rep('''       | Some _, Written_natural _ -> fail (Input.path "/pool" r) "two pool references hold one natural: the pool is interned by content"
       | Some _, _ -> fail (Input.path "/pool" r) "two pool references hold one value: the pool is interned by content"''',
'''       | Some c, _ ->
           let prior = Hashtbl.fold (fun k i found -> if i = c then Some k else found) class_of None in
           fail (Input.path "/pool" r)
             "duplicate pool content at %S (earlier label %s); keep one reference and redirect uses"
             r (match prior with Some name -> Printf.sprintf "%S" name | None -> "not identified")''')
# no profile suggestion changes canonical PRE (error branch only).
d=pathlib.Path('final');d.mkdir();(d/'program.ml').write_text(s)
patch=''.join(difflib.unified_diff(orig.splitlines(keepends=True),s.splitlines(keepends=True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml'))
pathlib.Path('delivery/FINAL.patch').write_text(patch)
