import pathlib,json,hashlib,runpy
q=pathlib.Path('q0661'); m=json.loads((q/'public-inputs.json').read_text())
by={r['path']:r['sha256'] for r in m['files']}
def check(path):
 p=q/'inputs'/path; assert hashlib.sha256(p.read_bytes()).hexdigest()==by[path]
 return p
ns=runpy.run_path(str(check('examples/run.py')),run_name='bound_shelf_adapter')
cats=json.loads(check('examples/catalogue.json').read_text())
def j(x):
 if x is None:return 'J.null'
 if isinstance(x,str):return '(J.str '+json.dumps(x,ensure_ascii=False)+')'
 if isinstance(x,int) and not isinstance(x,bool):return '(J.num '+str(x)+')'
 if isinstance(x,list):return '(J.arr ['+', '.join(j(u) for u in x)+'])'
 if isinstance(x,dict):return '(J.obj ['+', '.join('('+json.dumps(k,ensure_ascii=False)+', '+j(v)+')' for k,v in x.items())+'])'
 raise ValueError(x)
rows=[]; defs=[]
for i,n in enumerate(['01-add-and-budget','05-first-rule','07-exact-difference'],1):
 p='examples/'+n
 row=next(r for r in cats if r['name']==n)
 t=json.loads(check(p+'/program.json').read_bytes());x=json.loads(check(p+'/input-1.json').read_bytes())
 d,b,claim=ns['make_start'](t,row['kind'],x)
 ans=json.loads(check(p+'/answers.json').read_bytes())[0]
 assert claim is None
 (q/'examples'/f'start{i}.json').write_bytes(b)
 rows.append(dict(shelf=n,entry='input-1.json',result=ans['ending']['result'],paid=ans['paid'],bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 defs.append(f'def raw{i} : J := {j(json.loads(b))}\ndef bytes{i} : ByteArray := ({json.dumps(b.decode("ascii"))} : String).toUTF8\n')
(q/'examples'/'STARTS.json').write_text(json.dumps(rows,indent=2)+'\n')
pathlib.Path((q/'workpath').read_text().strip()+'/src/reference/lean/E4/ShelfData661.lean').write_text('import LoomE4.Decode\nnamespace LoomE4.Shelf661\nopen LoomE4.Decode\n'+'\n'.join(defs)+'\nend LoomE4.Shelf661\n')
