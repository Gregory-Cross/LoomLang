"""Suggestion-only default; explicit opt-in emit scratch candidate, not optimizer license."""
import json,sys,argparse,copy,pathlib
def kids(a):
 k=a[0]
 if k in ('call','prim'):return a[2]
 if k=='tuple':return a[1]
 if k=='case':return [a[3]]
 if k=='length':return a[1:]
 if k in ('get','let'):return a[1:]
 if k=='case_of':return [a[1]]+[x[1] for x in a[3]]+([] if a[4] is None else [a[4]])
 return []
def mapkids(a,fn):
 a=copy.deepcopy(a);k=a[0]
 if k in ('call','prim'):a[2]=[fn(x) for x in a[2]]
 elif k=='tuple':a[1]=[fn(x) for x in a[1]]
 elif k=='case':a[3]=fn(a[3])
 elif k=='length':a[1]=fn(a[1])
 elif k in ('get','let'):a[1:]=[fn(x) for x in a[1:]]
 elif k=='case_of':a[1]=fn(a[1]);a[3]=[[j,fn(x)] for j,x in a[3]];a[4]=None if a[4] is None else fn(a[4])
 return a
def end(sites,s):
 while sites[s][0]=='let':s=sites[s][2]
 return s
def operands(sites):
 "sites whose value is an operand of prim, length or get, also through let bodies"
 out=set()
 for a in sites.values():
  for s in kids(a) if a[0] in ('prim','length','get') else ():
   out.add(s)
   while sites[s][0]=='let':s=sites[s][2];out.add(s)
 return out
def suggestions(g):
 "W is the saving at each reach of the site; admit the changed start again"
 defs=g['definitions'];out=[]
 for d,v in defs.items():
  sites=v['sites'];ops=operands(sites)
  for s,a in sites.items():
   if a[0]=='let':
    z=sites[a[1]]
    if sites[a[2]]==['local',d+'.'+s]:
     if not (s in ops and sites[end(sites,a[1])][0]=='case_of'):out.append({'def':d,'site':s,'rule':1,'W':1})
    elif z[0] in ('local','literal'):out.append({'def':d,'site':s,'rule':3,'W':1})
   if a[0]!='call' or d==a[1] or not all(sites[x][0] in ('local','literal') for x in a[2]):continue
   f=defs[a[1]]
   if 'root' not in f or len(f['sites'])>8:continue
   if any(x[0] in ('let','case_of') or x[0]=='call' and x[1] in (d,a[1]) for x in f['sites'].values()):continue
   if any(x[0]=='local' and x[1] not in {a[1]+'.'+p for p in f['parameters']} for x in f['sites'].values()):continue
   # no shared written child except repeat operand, expansion copies each reach.
   out.append({'def':d,'site':s,'rule':8,'callee':a[1],'W':1+len(a[2]),'C':0})
 return out
def rewrite(g):
 g=copy.deepcopy(g);old=copy.deepcopy(g);ls=suggestions(old);defs=g['definitions'];kept=[]
 for q in ls:
  if q['rule']!=8 or any(z['def']==q.get('callee') for z in ls):continue # suggestions only for 1,3; not applied in this explicit experiment
  d,s=q['def'],q['site'];sites=defs[d]['sites'];a=old['definitions'][d]['sites'][s];f=old['definitions'][a[1]]
  args=dict(zip([a[1]+'.'+p for p in f['parameters']],[copy.deepcopy(sites[t]) for t in a[2]],strict=True));counter=0
  def fresh():
   nonlocal counter
   while True:
    counter+=1;n='dot384_'+s+'_'+str(counter)
    if n not in sites and n not in defs[d]['parameters']:return n
  def clone(t,dest=None):
   dest=dest or fresh();v=f['sites'][t]
   sites[dest]=copy.deepcopy(args[v[1]]) if v[0]=='local' else mapkids(v,lambda x:clone(x))
   return dest
  clone(f['root'],s)
  for t in set(a[2]):del sites[t]
  kept.append(q)
 return g,ls,kept
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('document');p.add_argument('--emit');a=p.parse_args()
 doc=json.loads(pathlib.Path(a.document).read_text());g=doc.get('program',doc)
 if not a.emit:print(json.dumps(suggestions(g),indent=2))
 else:
  assert 'program' in doc;new,ls,kept=rewrite(g);doc['program']=new;out=pathlib.Path(a.emit);assert not out.exists();out.write_text(json.dumps(doc,separators=(',',':'))+'\n');print(json.dumps({'suggestions':ls,'applied':kept},indent=2))
