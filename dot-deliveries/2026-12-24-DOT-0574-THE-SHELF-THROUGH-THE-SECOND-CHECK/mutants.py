"""Construct coherent C-text mistakes via edited source; checker still receives original source."""
import sys, pathlib, json, copy
import importlib.util
spec=importlib.util.spec_from_file_location('shelf_check',pathlib.Path(__file__).parent/'shelf-check.py');sc=importlib.util.module_from_spec(spec);spec.loader.exec_module(sc)
q=sc.q
class Sink:
 def __init__(self):self.stop=None
 def append(self,x):
  if 'stop'in x.get('terminal',{}):self.stop=x
 def __reversed__(self):return iter([self.stop] if self.stop else [])
def model(d,b):
 c,_=sc.a1_emit.emit(b,'production');m=sc.reader.read(c,d);ma=sc.machine.Machine(m,d,limit=float('inf'));ma.printer.lines=Sink();_,end,_,n=ma.run();return c,m,ma,end,n
def path(d,m,ma):
 # identify all reached result-bearing sites in entry; prune calls paths, but include call itself
 n=d['program']['entry'];sites=d['program']['definitions'][n]['sites']
 reached={e[0] for e in ma.events}
 # structure AST path to actual final paid entry site: use last event in entry whose occurrence has result-bearing path
 paths={}
 def walk(s,acc):
  paths[s]=acc+[s];x=sites[s]
  if x[0]=='let':walk(x[2],paths[s])
  elif x[0]=='case_of':
   for _,a in x[3]:walk(a,paths[s])
   if x[4] is not None:walk(x[4],paths[s])
 walk(d['program']['definitions'][n]['root'],[])
 for e in reversed(ma.events):
  prefix=n+'.'
  if e[0].startswith(prefix) and e[0][len(prefix):] in paths:return paths[e[0][len(prefix):]]
 return []
def edit(d,s,k):
 z=copy.deepcopy(d);defn=z['program']['definitions'][z['program']['entry']];sites=defn['sites']
 if k=='08':sites[s]=['literal','prime']
 else:
  # use a fresh payload literal; avoids relying on removed child binders
  new='faultpayload';assert new not in sites;sites[new]=['literal','empty'];sites[s]=['case','pell',0,new]
 seen=set()
 def visit(t):
  if t in seen:return
  seen.add(t)
  for a in sc.reader.children(sites[t]):visit(a)
 visit(defn['root']);defn['sites']={a:b for a,b in sites.items() if a in seen}
 return z
def main(k):
 pathfile=next((q/'inputs/dot-deliveries').glob('*0568*'))/'CASES.json'
 cases=[r for r in json.loads(pathfile.read_bytes()) if r['program']==k and r['cohort']=='changed']
 d,b,claim=sc.get(k,'2','3');inputs=[('input-2',d,b,claim)]
 p=next((q/'tree/examples').glob(k+'*/program.json'));t=json.loads(p.read_bytes());kind='prime' if k=='08' else 'pell'
 for r in cases:
  d,b,claim=sc.shelf.make_start(t,kind,r['input']);inputs.append((r['id'],d,b,claim))
 done=set()
 for id,d,b,claim in inputs:
  try:c,m,ma,end,n=model(d,b)
  except Exception as e:print(json.dumps(dict(type='control-incomplete',program=k,input=id,reason=str(e)[:120])),flush=True);continue
  if end[0]!='result' or end[1]==claim:continue
  ps=path(d,m,ma)
  for s in ps:
   if s in done:continue
   z=edit(d,s,k);zb=sc.shelf.raw(z)
   try:cc,_,_,zz,steps=model(z,zb)
   except Exception as e:print(json.dumps(dict(type='candidate-incomplete',program=k,input=id,site=s,reason=str(e)[:120])),flush=True);continue
   if zz!=('result',claim):print(json.dumps(dict(type='not-positive',program=k,input=id,site=s,ending=zz)),flush=True);continue
   try:sc.reader.read(cc,d);refusal=None
   except Exception as e:refusal=type(e).__name__+': '+str(e)[:160]
   done.add(s)
   print(json.dumps(dict(type='mutation',program=k,input=id,site=s,old_start_sha=sc.sha(b),new_start_sha=sc.sha(zb),old_C_sha=sc.sha(c),new_C_sha=sc.sha(cc),old_end=end,new_end=zz,refusal=refusal,steps=steps)),flush=True)
   if len(done)==10:return
if __name__=='__main__':main(sys.argv[2])
