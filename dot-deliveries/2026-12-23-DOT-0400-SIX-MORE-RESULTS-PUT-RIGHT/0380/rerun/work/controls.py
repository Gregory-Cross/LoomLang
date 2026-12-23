from native import *
from itertools import permutations
from copy import deepcopy

def make_doc(key,n,defs,pool=None):
 d=json.loads((P/'DRAW.jsonl').open().readline())['doc'];d.update(start=key,program=dict(entry='main',definitions=defs),pool=dict(empty=['tuple',[]],none=['case','option',2,0,'empty'],n=n,**(pool or {})),admissions={'input':'n'},selection=['main','entry',1]);return d

def defn(ps,root,sites):return dict(parameters=ps,root=root,sites=sites)
def gen():
 d=json.loads((P/'DRAW.jsonl').open().readline())['doc'];m=Model(d).run();first=next(c for c in m['calls'] if c[0].startswith('f') and c[2].startswith('f'));E=first[6];site=m['trace'][E-1][:3];pre=sum(x[4] for x in m['trace'][:E-1]);out=[]
 for key,changes in [('work',{'W':pre}),('construction',{'C':0}),('before-quote',{}),('hold',{}),('commit',{})]:
  x=deepcopy(d);x['start']=key;x['grant'].update(changes);x['selection']=site
  if key in ('before-quote','hold','commit'):x['context']['schedule']={'selection':site,'after':key,'cause':'dot-control'}
  out.append((key,x))
 base={'main':defn(['p'],'callf',{'callf':['call','f',['x']],'x':['local','main.p']}),'f':defn(['p'],'callg',{'callg':['call','g',['x']],'x':['local','f.p']}),'g':dict(parameters=['p'],rules=[dict(patterns=[['con','truth',1,[]]],body='z')],sites={'z':['literal','n']})};out.append(('unmatched',make_doc('unmatched',2,base)))
 base={'main':defn(['p'],'add',{'add':['prim','add',['call','one']],'call':['call','f',['x']],'x':['local','main.p'],'one':['literal','one']}),'f':defn(['p'],'x',{'x':['local','f.p']})};out.append(('residual',make_doc('residual',2,base,{'one':1})))
 ops={'root':['tuple',['add','sub','compare','length','get']]}
 for op in ('add','sub','compare'):ops[op]=['prim',op,[op+'e',op+'n']];ops[op+'e']=['literal','empty'];ops[op+'n']=['local','main.p']
 ops.update(length=['length','ln'],ln=['local','main.p'],get=['get','gn','gi'],gn=['local','main.p'],gi=['local','main.p']);out.append(('wrong-kind',make_doc('wrong-kind',2,{'main':defn(['p'],'root',ops)})))
 return out

def grow(n):
 D={'main':defn(['p'],'call',{'call':['call','f',['x','e']],'x':['local','main.p'],'e':['literal','empty']})}
 for a,b in [('f','g'),('g','f')]:
  D[a]=defn(['n','p'],'root',{'root':['case_of','cmp','order',[[0,'base0'],[1,'base1'],[2,'call']],None],'cmp':['prim','compare',['n0','z']],'n0':['local',a+'.n'],'z':['literal','zero'],'base0':['local',a+'.p'],'base1':['local',a+'.p'],'call':['call',b,['minus','nest']],'minus':['prim','sub',['n1','one']],'n1':['local',a+'.n'],'one':['literal','one'],'nest':['tuple',['p']],'p':['local',a+'.p']})
 return make_doc('grow'+str(n),n,D,{'zero':0,'one':1})
def zero_turn():
 D={'main':defn(['p'],'call',{'call':['call','f',['x']],'x':['local','main.p']}),'f':defn(['p'],'root',{'root':['case_of','cmp','order',[[0,'ret0'],[1,'ret1'],[2,'call']],None],'cmp':['prim','compare',['x','zero']],'x':['local','f.p'],'zero':['literal','n'],'ret0':['local','f.p'],'ret1':['local','f.p'],'call':['call','g',['arg']],'arg':['local','f.p']}),'g':defn(['p'],'root',dict(root=['tuple',['x'+str(i) for i in range(20)]],**{'x'+str(i):['local','g.p'] for i in range(20)}))}
 return make_doc('zero-turn',0,D)

def pred():
 panel=gen();PRED=[]
 for name,d in panel:
  for p in ('scope','last'):
   b=Model(d,p,'none').run();a=Model(d,p,'all').run();assert all(b[k]==a[k] for k in ('W','C','E')) and b['terminal']==a['terminal'];assert a['peak']<=b['peak'];assert [x[:6]+x[7:] for x in a['trace']]==[x[:6]+x[7:] for x in b['trace']];PRED.append(dict(key=name,policy=p,doc=d,base=b,all=a))
 assert all(x['base']['terminal']['stop']=='host' for x in PRED if x['key'] in ('before-quote','hold','commit'))
 assert all(x['base']['terminal']['stop']==x['key'] for x in PRED if x['key'] in ('work','construction'))
 assert all('failure' in x['base']['terminal'] for x in PRED if x['key']=='unmatched');assert all(x['base']['terminal']=={'result':3} for x in PRED if x['key']=='residual')
 assert all(x['base']['terminal']=={'result':'⟨option.0(⟨⟩),option.0(⟨⟩),option.0(⟨⟩),option.0(⟨⟩),option.0(⟨⟩)⟩'} for x in PRED if x['key']=='wrong-kind')
 G=[]
 for n in (2,4,8,16):
  d=grow(n)
  for p in ('scope','last'):
   a=Model(d,p,'all').run();b=Model(d,p,'none').run();assert a['terminal']==b['terminal'];G.append(dict(n=n,policy=p,R=a['maxR'],V=a['maxV'],peak=a['peak'],baseline_R=b['maxR'],baseline_peak=b['peak'],result=a['terminal']))
 for p in ('scope','last'):
  rows=[r for r in G if r['policy']==p];assert len({r['R'] for r in rows})==1 and all(x['V']<y['V'] for x,y in zip(rows,rows[1:]))
 N=M=Y=0
 for k in range(1,5):
  for ss in permutations(range(6),k):
   f=Room(6,'f',1,0,None);hs=[Held(Val('nat',i%2,i),i) for i in range(k)]
   for j,x in zip(ss,hs):f.s[j]=x
   moves,cy=f.move(ss);assert f.s[:k]==hs and all(x is None for x in f.s[k:]);N+=1;M+=moves;Y+=cy
 z=zero_turn();ZR=room_and_reads(z)[0];b=Model(z).run();assert b['terminal']=={'result':0} and ZR['g']>b['peak'];summary=dict(growing_values=G,move_tests=N,moves=M,cycles=Y,zero_turn=dict(rooms=ZR,baseline_peak=b['peak'],upfront_g_room=ZR['g'],terminal=b['terminal']))
 (P/'CONTROLS-MODEL.json').write_bytes(enc(PRED));(P/'CONTROLS-SUMMARY.json').write_bytes(enc(summary));print(summary)

def actual():
 p=json.loads((P/'CONTROLS-MODEL.json').read_text());bins={k:(P/'../../q0378'/k/'build/evaluator').resolve() for k in BINS};assert all(sha(bins[k].read_bytes())==v for k,v in BINS.items());lock=(P/'../../loom-workshop-r5/build.lock').resolve();desk=lock.parent.parent/'queue-check.lock';rows=[]
 for x in p:
  d=x['doc'];m=x['base'];key=x['key'];policy=x['policy'];raw=enc(d);exe=bins[policy]
  with desk.open('ab') as a,lock.open('ab') as b:
   fcntl.flock(a,fcntl.LOCK_EX);fcntl.flock(b,fcntl.LOCK_EX)
   t=time.monotonic();fault=None;rc=None
   with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
    try:rc=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=TIME,preexec_fn=limits).returncode
    except subprocess.TimeoutExpired:fault='timeout'
    if o.tell()>=CAP or e.tell()>=CAP:fault='stream-cap'
    o.seek(0);e.seek(0);stdout=o.read();stderr=e.read();r=dict(key=key,policy=policy,exit=rc,cap=fault,stdout_sha256=sha(stdout),stdout_bytes=len(stdout),stderr_sha256=sha(stderr),stderr_bytes=len(stderr),input_sha256=sha(raw),child_s=round(time.monotonic()-t,6));
   if not fault:
    import io
    z=records(io.BytesIO(stdout));r.update(projection=z['projection'],failed=z['failed'],W=z['W'],C=z['C'],E=z['E'],peak=z['peak'],trace_equal=z['trace']==m['trace']);good=all(z[k]==m[k] for k in ('W','C','E','peak')) and z['trace']==m['trace'];term=m['terminal'];q=z['projection'] or {}
    if 'result' in term:good=good and q.get('result')==term['result']
    elif 'stop' in term:
     stop=q.get('stop',{});good=good and bool(stop) and (stop.get('axis')==term['stop'] if term['stop']!='host' else bool(z['failed']));good=good and bool(z['failed']) and [z['failed'][-1][k] for k in ('definition','occurrence','visit')]==term['site']
    else:good=good and 'failure' in q
    r['status']='MATCH' if good and rc==0 and not stderr else 'DIFF';r['model_terminal']=term
   else:r['status']='CAP'
   (P/f'control-{key}-{policy}.stdout').write_bytes(stdout);(P/f'control-{key}-{policy}.stderr').write_bytes(stderr);rows.append(r);print(key,policy,r['status'],r.get('projection'),flush=True)
 (P/'CONTROLS-NATIVE.json').write_bytes(enc(rows));return int(any(r['status']!='MATCH' for r in rows))
if __name__=='__main__':
 if sys.argv[1]=='pred':pred()
 else:raise SystemExit(actual())
