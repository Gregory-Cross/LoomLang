from restart import *
from base_model import evaluate, Run
import pathlib,random,statistics,sys,time,hashlib
P=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
# Read sealed 0406 generator only, not any external script or build path.
def drawgen(bound):
 s=(bound/'compare.py').read_text();c=s[s.index('def draws():'):s.index('def inputs():')]
 env={'random':random};exec(compile(c,'bound-0406-draws','exec'),env);return env['draws']()
def raw(d):return json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
def shell(i):
 return {'batch':'Snapshot434','start':str(i),'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'admissions':{'h':'x'},'pool':{'x':2,'y':3},'builtin_pool':[],'declarations':[],'offered':['h'],'grant':{'W':100000,'C':100000},'program':{'entry':'d','definitions':{}},'selection':['d','entry',1]}
def large(i):
 d=shell(1000+i);defs=d['program']['definitions'];sites={};last='d.p';count=25+i
 # build let chain backward, each initializer calls f(add(last,y)) or simply add.
 for j in range(count):
  start='l'+str(j);a='a'+str(j);b='b'+str(j);z='z'+str(j);c='c'+str(j)
  sites[a]=['local',last];sites[b]=['literal','y'];sites[z]=['prim','add',[a,b]]
  sites[c]=['call','f',[z]] if i%2 else ['tuple',[z]]
  # even: value is tuple, next add wrong kind. Use get or keep original input instead for next.
  if i%2: init=c
  else:
   del sites[c];init=z
  sites[start]=['let',init,'l'+str(j+1) if j+1<count else 'ret'];last='d.'+start
 sites['ret']=['tuple',['r0','r1']];sites['r0']=['local',last];sites['r1']=['local',last]
 defs['d']={'parameters':['p'],'root':'l0','sites':sites}
 if i%2:defs['f']={'parameters':['p'],'root':'r','sites':{'r':['local','f.p']}}
 d['selection']=['d','z'+str(count-2),1]
 if i in (6,7):d['context']['schedule']={'selection':['d','z'+str(count-2),1],'after':['hold','commit'][i-6],'cause':'large-stop'}
 if i==8:d['grant']['W']=1500
 if i==9:d['context']['schedule']={'selection':['d','z'+str(count-1),1],'after':'before-quote','cause':'large-before'}
 return d
def boundaries(d,ob):
 m=Machine(d,ob);states=[m.snapshot()];chunks=[]
 while not m.done:
  assert m.steps<10000
  m.step();chunks.append(m.pop_output());states.append(m.snapshot())
 return states,chunks
def panel(d,ob,all_cuts,log):
 states,chunks=boundaries(d,ob);cont=b''.join(chunks);r,b=evaluate(raw(d),ob)
 if r!=0 or cont!=b:
  log.write(json.dumps(dict(kind='mismatch',start=d['start'],observer=ob,baseline_sha=sha(b),new_sha=sha(cont),baseline_rc=r,first=next((k for k,(a,c) in enumerate(zip(b.splitlines(),cont.splitlines())) if a!=c),None)))+'\n');log.flush()
  raise ValueError('continuous baseline mismatch '+d['start'])
 n=len(states);inds=list(range(n)) if all_cuts else [k*(n-1)//99 for k in range(100)]
 assert len(set(inds))==len(inds)
 pref=0;offset=[0]
 for x in chunks:pref+=len(x);offset.append(pref)
 for j in inds:
  m=Machine.restore(d,ob,states[j]);assert m.steps==j and m.pop_output()==b''
  actual=complete(m);want=cont[offset[j]:];assert actual==want,(d['start'],ob,j)
  assert m.snapshot()==states[-1],(d['start'],ob,j,'terminal state')
  log.write(json.dumps(dict(kind='resume',start=d['start'],observer=ob,cut=j,state_bytes=len(states[j]),state_sha=sha(states[j]),suffix_sha=sha(want),suffix_bytes=len(want),prefix_bytes=offset[j]))+'\n')
 log.flush()
 return dict(start=d['start'],observer=ob,steps=n-1,cuts=len(inds),bytes=len(cont),sha256=sha(cont),median=statistics.median(map(len,states)),maximum=max(map(len,states)),minimum=min(map(len,states)),greater_than_prefix=sum(len(x)>offset[j] for j,x in enumerate(states)),end=json.loads(cont.splitlines()[-1])['kind'],ending=json.loads(cont.splitlines()[-1]).get('projection',{}))
def main():
 bound=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);start=time.monotonic();small=[];big=[];skipped=0
 with (out/'CUTS.jsonl').open('w') as log,(out/'RUNS.jsonl').open('w') as summaries:
  for d in drawgen(bound):
   ob='ordinary' if len(small)%2==0 else 'linked-exact';rc,b=evaluate(raw(d),ob)
   if rc!=0 or not b:skipped+=1;continue
   x=panel(d,ob,True,log);small.append(x);summaries.write(line(dict(panel='small',**x)));summaries.flush()
   if len(small)==200:break
  for i in range(10):
   d=large(i);(out/('large-'+str(i)+'.json')).write_bytes(raw(d));x=panel(d,'linked-exact' if i%2 else 'ordinary',False,log);big.append(x);summaries.write(line(dict(panel='large',**x)));summaries.flush()
 print(json.dumps(dict(small=len(small),small_cuts=sum(x['cuts']for x in small),large=len(big),large_cuts=sum(x['cuts']for x in big),excluded=skipped,seconds=time.monotonic()-start)))
if __name__=='__main__':main()
