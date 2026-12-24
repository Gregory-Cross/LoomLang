from pathlib import Path
import hashlib,json,runpy
q=Path('q0666'); rows=json.loads((q/'public-inputs.json').read_text())['files']
by={r['path']:r['sha256'] for r in rows}
def get(rel):
 p=q/'inputs'/rel
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==by[rel]
 return p
ns=runpy.run_path(str(get('examples/run.py')),run_name='bound_shelf_adapter')
cats=json.loads(get('examples/catalogue.json').read_text())
def template(defs,pool):
 return {'program':{'entry':'main','definitions':defs},'declarations':[],'builtin_pool':[],'pool':pool}
def plain(params,root,sites):return dict(parameters=params,root=root,sites=sites)
def ruled(params,rules,sites):return dict(parameters=params,rules=rules,sites=sites)
def tag(c,j,x):return {'case':c,'number':j,'payload':x}
def program_input(t,value):return t,'value',{'data':value,'grant':{'W':1000,'C':200}}
base=template({'main':plain(['x'],'look',{'look':['case_of','subject','truth',[[0,'lo'],[1,'hi']],None],'subject':['local','main.x'],'lo':['literal','seven'],'hi':['literal','nine']})},{'seven':7,'nine':9})
rule1=template({'main':plain(['x'],'go',{'go':['call','pick',['p']],'p':['local','main.x']}),
 'pick':ruled(['p'],[{'patterns':[['con','option',0,[]]],'body':'lo'},{'patterns':[['con','option',1,[['var','v']]]],'body':'hi'}],{'lo':['literal','seven'],'hi':['literal','nine']})},{'seven':7,'nine':9})
main2=plain(['x'],'go',{'go':['call','pick',['left','right']],'left':['get','lsub','lidx'],'lsub':['local','main.x'],'lidx':['literal','zero'],'right':['get','rsub','ridx'],'rsub':['local','main.x'],'ridx':['literal','one']})
nested=template({'main':main2,'pick':ruled(['p','q'],[
 {'patterns':[['con','option',1,[['con','truth',1,[['var','v']]]]],['var','rest']],'body':'sum'},
 {'patterns':[['var','other'],['var','rest']],'body':'fallback'}],
 {'sum':['prim','add',['arg1','arg2']],'arg1':['local','pick.r0.v'],'arg2':['local','pick.r0.rest'],'fallback':['local','pick.r1.rest']})},{'zero':0,'one':1})
payload=template({'main':main2,'pick':plain(['p','q'],'look',{
 'look':['case_of','subject','truth',[[0,'lo'],[1,'sum']],None],'subject':['local','pick.p'],
 'lo':['literal','seven'],'sum':['prim','add',['arg1','arg2']],'arg1':['local','pick.look.b1'],'arg2':['local','pick.q']})},{'zero':0,'one':1,'seven':7})
cases=[
 ('mini-case-zero',*program_input(base,tag('truth',0,[])),7),
 ('mini-case-one',*program_input(base,tag('truth',1,[])),9),
 ('mini-ruled',*program_input(rule1,tag('option',1,5)),9),
 ('nested-two-params',*program_input(nested,[tag('option',1,tag('truth',1,5)),11]),16),
 ('payload-two-params',*program_input(payload,[tag('truth',1,5),11]),16)]
for n,answer in [('02-larger-number',6),('03-recursive-sum',6),('05-first-rule',7)]:
 p='examples/'+n; r=next(r for r in cats if r['name']==n)
 inp='input-2.json' if n=='03-recursive-sum' else 'input-1.json'
 cases.append((n,json.loads(get(p+'/program.json').read_bytes()),r['kind'],json.loads(get(p+'/'+inp).read_bytes()),answer))
def j(x):
 if x is None:return 'J.null'
 if isinstance(x,str):return '(J.str '+json.dumps(x,ensure_ascii=False)+')'
 if type(x)==int:return '(J.num '+str(x)+')'
 if isinstance(x,list):return '(J.arr ['+', '.join(j(u) for u in x)+'])'
 if isinstance(x,dict):return '(J.obj ['+', '.join('('+json.dumps(k,ensure_ascii=False)+', '+j(v)+')' for k,v in x.items())+'])'
 raise ValueError(x)
out=[];ds=[]
for i,(name,t,kind,x,expected) in enumerate(cases,1):
 d,b,claim=ns['make_start'](t,kind,x);assert claim is None
 f=q/'examples'/f'start{i}.json';f.write_bytes(b)
 out.append(dict(name=name,expected=expected,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 ds.append(f'def raw{i}:J := {j(json.loads(b))}\ndef bytes{i}:ByteArray := ({json.dumps(b.decode("ascii"))}:String).toUTF8')
(q/'examples/STARTS.json').write_text(json.dumps(out,indent=2)+'\n')
w=Path((q/'workpath').read_text().strip())/'src/reference/lean/E4'
(w/'ShelfData666.lean').write_text('import LoomE4.Decode\nnamespace LoomE4.Shelf666\nopen LoomE4.Decode\n'+'\n'.join(ds)+'\nend LoomE4.Shelf666\n')
