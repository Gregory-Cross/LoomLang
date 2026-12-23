"""Produce exact source-only proposed patches and staged build inputs. No Git edits."""
import pathlib,hashlib,json,difflib
P=pathlib.Path('inputs/reference/ocaml/src')
O=pathlib.Path('delivery')
p=P/'program.ml';original=p.read_text()
path_old='''  let path parent key =
    let escape ch = match ch with '~' -> "~0" | '/' -> "~1" | _ -> String.make 1 ch in
    parent ^ "/" ^ String.concat "" (List.map escape (List.of_seq (String.to_seq key)))'''
path_new='''  let path parent key =
    let escaped = Buffer.create (String.length key) in
    String.iter (function
      | '~' -> Buffer.add_string escaped "~0"
      | '/' -> Buffer.add_string escaped "~1"
      | ch -> Buffer.add_char escaped ch) key;
    parent ^ "/" ^ Buffer.contents escaped'''
assert original.count(path_old)==1
full=original.replace(path_old,path_new)
pathonly=full
# Keep diagnostics and counter decisions separate; only message formatting at same failure.
old='''      let excess r =
        fail (Input.path "/pool" r)
          "the walk of the admitted roots reached its bound of %d entries" walk_bound in'''
new='''      let excess reserved r =
        fail (Input.path "/pool" r)
          "%s limit exceeded (%d); use fewer %s"
          (if reserved then "Reserved distinct-label walk" else "Offered/literal path-visit walk")
          walk_bound (if reserved then "distinct reserved labels" else "offered/literal path visits") in
      let excess_ground r =
        fail (Input.path "/pool" r)
          "Reserved ground-count limit exceeded (%d); inspect faulty root descriptors and alternatives"
          walk_bound in'''
def replace(a,b,count=1):
 global full
 assert full.count(a)==count,(a,full.count(a),count)
 full=full.replace(a,b)
replace(old,new)
replace('if !reserved_total > walk_bound then excess r','if !reserved_total > walk_bound then excess_ground r')
replace('                  excess r\n','                  excess reserved r\n')
# Legacy ground path has separate counter too; previous error same as walk.
replace('''          fail (Input.path "/pool" r)
            "the walk of the admitted roots reached its bound of %d entries" walk_bound;''',
'''          fail (Input.path "/pool" r)
            "Reserved ground-count limit exceeded (%d); inspect faulty root descriptors and alternatives" walk_bound;''')
# Legacy walk may be cumulative; don't call it E3 specific or promise separate bounds.
replace('"the walk of the admitted roots reached its bound of %d entries" walk_bound;',
        '"Root-walk visit limit exceeded (%d); use fewer root-path visits" walk_bound;')
# Direct static text changes only; retain exact format slots and pointer.
changes={
'expected an object':'expected an object; use named members in braces',
'expected an array':'expected an array; use ordered elements in brackets',
'expected a string':'expected a string; use a quoted UTF-8 name or text',
'expected a natural':'expected a natural; use a canonical decimal numeral',
'missing member %s':'missing member %s; supply the required field',
'unknown member %s':'unknown member %s; remove it or use the documented member name',
'missing form':'missing form tag; supply the first array element',
'unknown pattern form':'unknown pattern form; use var or con with its fields',
'unknown E3 primitive':'unknown E3 primitive; choose add, sub or compare',
'unknown B8 primitive':'unknown B8 primitive; choose divmod or compare',
'unknown B13 primitive':'unknown B13 primitive; use the reading-supported operation',
'unknown site form':'unknown site form; check the operation spelling and profile',
'unknown pool entry form':'unknown pool entry form; use a value form admitted by the profile',
'empty natural backing':'empty natural backing; supply at least one binary digit',
'width differs from the supplied digit extent':'width differs from the supplied digit extent; make width equal the number of digits',
'expected a binary digit':'expected a binary digit; use 0 or 1',
'noncanonical high zero':'noncanonical high zero; remove high zero digits except the single zero',
'expected reserved roots':'missing reserved roots; supply builtin_pool (possibly empty)',
'field outside %s':'field outside %s; omit this member on the selected profile',
'one code for both answers':'one code for both answers; supply distinct accept and reject naturals',
'definition %s has either a root site or a list of rules':'definition %s needs exactly one of root (site name) or rules (array); correct its shape',
'cyclic occurrence':'cyclic occurrence; make child edges acyclic',
'occurrence walk bound':'occurrence walk bound reached; reduce distinct site/scope pairs',
'unknown site %s.%s':'unknown site %s.%s; use a written site in this definition',
'unknown definition %s':'unknown definition %s; use a written definition name',
'unbound local %s at %s.%s':'unbound local %s at %s.%s; name a unique in-scope binder',
'literal outside the pool at %s.%s':'literal outside the pool at %s.%s; use a defined catalogue reference',
'argument count at %s.%s':'argument count mismatch at %s.%s; match the callee parameter count',
'unreachable site in %s':'unreachable site in %s; connect it to a root or rule body, or remove it',
'analysis as a live primitive operand':'analysis as a live primitive operand; use a call or paid local read boundary if appropriate',
'the family or edition of the fixture key is missing or inconsistent':'fixture key family or edition missing/inconsistent; use batch/start@edition as required',
'the key differs from the document\'s batch and start':'purchase key differs from the document; use batch/start or its qualified fixture key and reading',
'no definition':'no definition; supply the entry definition',
'no priced event at %s.%s':'no priced event at %s.%s; select a priced occurrence',
}
edits=[]
for a,b in changes.items():
 aa=json.dumps(a,ensure_ascii=False);bb=json.dumps(b,ensure_ascii=False)
 count=full.count(aa)
 assert count,(a,count)
 # Only literal diagnostic templates in source; no public causes match these complete strings.
 full=full.replace(aa,bb);edits.append([a,b,count])
for label,data in [('path-only',pathonly),('joined',full)]:
    d=pathlib.Path(label);d.mkdir()
    (d/'program.ml').write_text(data)
    patch=''.join(difflib.unified_diff(original.splitlines(keepends=True),data.splitlines(keepends=True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml'))
    (O/f'{label}.patch').write_text(patch)
(O/'MESSAGE-CHANGES.json').write_text(json.dumps(edits,indent=2)+'\n')
print(len(edits),'message templates')
