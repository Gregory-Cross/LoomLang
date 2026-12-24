import importlib.util,pathlib,sys,json,copy
sp=importlib.util.spec_from_file_location('mutants',pathlib.Path(__file__).parent/'mutants.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
sc=m.sc;k=sys.argv[2];d,b,claim=sc.get(k,'2','3');c,mm,ma,end,st=m.model(d,b)
if end[0]!='result' or end[1]==claim:raise ValueError('not a negative control')
seen=set(e[0] for e in ma.events)
done=0
for n,df in [('prime',d['program']['definitions']['prime'])]:
 if n==d['program']['entry'] or 'root' not in df:continue
 paths=[]
 def walk(s):
  paths.append(s);x=df['sites'][s]
  if x[0]=='let':walk(x[2])
  elif x[0]=='case_of':
   for _,a in x[3]:walk(a)
   if x[4] is not None:walk(x[4])
 walk(df['root'])
 for s in paths:
  # no need for paid root to be present: structural sites reached if descendants reached
  z=copy.deepcopy(d);defn=z['program']['definitions'][n];sites=defn['sites']
  if k=='08':sites[s]=['literal','true']
  else:
   new='faultpayload';sites[new]=['literal','empty'];sites[s]=['case','pell',0,new]
  reachable=set()
  def visit(t):
   if t in reachable:return
   reachable.add(t)
   for a in sc.reader.children(sites[t]):visit(a)
  visit(defn['root']);defn['sites']={a:v for a,v in sites.items() if a in reachable}
  zb=sc.shelf.raw(z)
  try:cc,_,_,zz,steps=m.model(z,zb)
  except Exception as e:continue
  if zz!=('result',claim):continue
  try:sc.reader.read(cc,d);refusal=None
  except Exception as e:refusal=type(e).__name__+': '+str(e)[:160]
  print(json.dumps(dict(type='helper-mutation',program=k,input='input-2',definition=n,site=s,old_start_sha=sc.sha(b),new_start_sha=sc.sha(zb),old_C_sha=sc.sha(c),new_C_sha=sc.sha(cc),old_end=end,new_end=zz,refusal=refusal,steps=steps)),flush=True)
  done+=1
  if done==int(sys.argv[3]):raise SystemExit(0)
