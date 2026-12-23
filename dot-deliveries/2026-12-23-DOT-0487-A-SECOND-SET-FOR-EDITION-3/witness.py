import json,pathlib,sys,importlib.util,hashlib
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';p=d/'second';(p/'documents').mkdir(parents=True,exist_ok=True)
sp=importlib.util.spec_from_file_location('cand',d/'base-candidates.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
rows=[] 
def add(name,doc,value,pair):
 raw=(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 (p/'documents'/f'{name}.json').write_bytes(raw)
 rows.append(dict(name=name,document=hashlib.sha256(raw).hexdigest(),expected=value,paid=pair))
for n in range(8,28):
 name=f'length-{n}';add(name,m.start(name,{'a':['tuple',['v']*n],'v':2},{'a':['local','d.p'],'r':['length','a']},'r'),n,[3+n.bit_length(),n.bit_length()])
 name=f'tuple-{n}';sites={str(i):['local','d.p'] for i in range(n)};sites['r']=['tuple',[str(i) for i in range(n)]]
 add(name,m.start(name,{'a':2},sites,'r'),'⟨'+','.join(['2']*n)+'⟩',[4*n+2,n+1])
 for op in ('add','sub'):
  a=1<<(n-1);b=1;value,w,c=m.quote(op,a,b)
  name=f'{op}-{n}';add(name,m.start(name,{'a':a,'b':b},{'a':['local','d.p'],'b':['literal','b'],'r':['prim',op,['a','b']]},'r'),value,[w+3,c])
(p/'predictions.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
