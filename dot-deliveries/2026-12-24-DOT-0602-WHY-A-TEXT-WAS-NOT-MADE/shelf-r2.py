import sys,pathlib,json,copy,hashlib,importlib.util,time
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);i=int(sys.argv[3]);modified=sys.argv[4]=='modified'
sys.path[:0]=[str(q/'delivery/independent'),str(T/'compiler/m2/machine')]
from judge import judge,read
from source_plan import build,presentation_order
from canonical_writer import write
from rule_reader import parse,bind_source,body_check
from invariants import local_shape,plans,diagnostics,unscreened
from rule_machine import Machine
import a1_emit
sp=importlib.util.spec_from_file_location('shelf_runner',T/'examples/run.py');sr=importlib.util.module_from_spec(sp);sp.loader.exec_module(sr)
rows=json.loads((T/'examples/catalogue.json').read_text());items=[]
for r in rows:
 p=T/'examples'/r['name'];t,_=sr.read(p/'program.json',r['program_sha256']);ans,_=sr.read(p/'answers.json',r['answers_sha256'])
 for a in ans:
  x,_=sr.read(p/a['input'],a['sha256']);items.append((r,t,x,a))
r,t,x,a=items[i];H=lambda b:hashlib.sha256(b).hexdigest()
if modified:
 assert r['name'].startswith(('07-','14-'))
 t=copy.deepcopy(t);pool=t['pool'];empty=next((k for k,v in pool.items() if v==['tuple',[]]),None)
 if empty is None:
  empty="dot602_empty";assert empty not in pool;pool[empty]=["tuple",[]]
 none=next((k for k,v in pool.items() if v==['case','option',2,0,empty]),None)
 if none is None:none='dot602_none';assert none not in pool;pool[none]=['case','option',2,0,empty]
 for name,z in t['program']['definitions'].items():
  if 'rules' not in z:continue
  if any(all(p[0]=='var' for p in rr['patterns']) for rr in z['rules']):continue
  site='dot602fallback';assert site not in z['sites'];z['sites'][site]=['literal',none]
  z['rules'].append({'patterns':[['var','u'+str(j)] for j in range(len(z['parameters']))],'body':site})
d,b,claim=sr.make_start(t,r['kind'],x,r.get('profile','a3b-pair'));out={'i':i,'name':r['name'],'input':a['input'],'modified':modified,'start_sha':H(b),'judge':judge(b)['kind'],'linked_judge':judge(b,'linked-exact')['kind']};tm=time.monotonic()
try:c,_=a1_emit.emit(b,'production');out.update(image='TEXT',text_sha=H(c),text_bytes=len(c))
except Exception as e:out.update(image='NO_TEXT',reason=str(e)[:100]);print(json.dumps(out));sys.exit()
if modified:
 try:
  m=build(d,screened=True);out['writer_exact']=write(presentation_order(c,m))==c
  m=parse(c);bind_source(d,m);m['source_parameters']={n:z['parameters'] for n,z in d['program']['definitions'].items()};unscreened(m);local_shape(m,d);plans(m);body_check(m);diagnostics(m);ma=Machine(m,d,limit=50000);_,end,sample,_=ma.run();z={end[0]:end[1] if end[0]=='result' else {'axis':end[1]} if end[0]=='stop' else end[1]}
  out.update(model='COMPLETE',ending_same=z==a['ending'],paid_same=ma.spent==a['paid'],normal_none=z=={'result':'option.0(⟨⟩)'})
  for o in ('ordinary','linked-exact'):
   b=ma.printer.render(o,end,sample);out[o]={'sha':H(b),'bytes':len(b)};del b
 except Exception as e:out.update(model='NO_MODEL',model_reason=str(e)[:100])
out['seconds']=round(time.monotonic()-tm,6);print(json.dumps(out))
