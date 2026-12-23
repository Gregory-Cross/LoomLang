p='new55/program.ml'; s=open('ref55/program.ml').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
sub('      let hit,result = Index.intern index (key,slots) ~fresh in',
    '      let hit,result = if mixed then false,fresh () else Index.intern index (key,slots) ~fresh in')
sub('''               let interned, reference =
                 Index.intern index key ~fresh:fresh_name
               in''','''               let interned, reference =
                 if mixed then false,fresh_name () else Index.intern index key ~fresh:fresh_name
               in''')
sub('let hit, reference = match identify numbers key with','let hit, reference = match (if mixed then None else identify numbers key) with')
sub('    let found = identify naturals key in','    let found = if mixed then None else identify naturals key in')
sub('''  let e3_mode = e3 tuple_name in
''','''  let e3_mode = e3 tuple_name in
  if e3_mode then List.iter (fun (k,v) ->
    if text (member k descriptors) <> v then fail ("/context/descriptors/" ^ k) "expected %s" v)
    ["canonical","K0";"hash","H0"];
''')
open(p,'w').write(s)
p='new55/json.ml'; s=open('ref55/json.ml').read()
sub('''  | Dict kvs ->
''','''  | Dict kvs ->
    let kvs = List.filter (function ("interned", Bool _) -> false | _ -> true) kvs in
''')
open(p,'w').write(s)
