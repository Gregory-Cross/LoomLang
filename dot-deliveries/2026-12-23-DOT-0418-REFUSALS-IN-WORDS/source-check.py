import ast,hashlib,pathlib,sys
a,b=[ast.parse(pathlib.Path(p).read_text()) for p in sys.argv[1:]]
def dump(x):return ast.dump(x,include_attributes=False)
af={n.name:n for n in a.body if isinstance(n,ast.FunctionDef)}
bf={n.name:n for n in b.body if isinstance(n,ast.FunctionDef)}
assert set(bf)==set(af)|{'_outer_problem','_prepare'}
for name in af:
 if name=='prepare':
  assert [dump(n) for n in af[name].body]==[dump(n) for n in bf['_prepare'].body]
  assert dump(af[name].args)==dump(bf['_prepare'].args)==dump(bf['prepare'].args)
 else:assert dump(af[name])==dump(bf[name]),name
assert [dump(n) for n in a.body if not isinstance(n,ast.FunctionDef)]==[dump(n) for n in b.body if not isinstance(n,ast.FunctionDef)]
print('all',len(af)-1,'other top-level functions unchanged; prepare body and signature exact AST; external imports and other statements unchanged')
