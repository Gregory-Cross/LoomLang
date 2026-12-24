"""Source-derived E3/E4 physical plan. No emitted C is read."""
from rule_reader import check,children,bind_source
from invariants import local_shape,plans,unscreened
from plan_walk import certify,tail_sites
import re

def build(doc,screened=False):
 pr=doc['program'];defs=pr['definitions'];entry=pr['entry'];ns=[entry,*sorted(set(defs)-{entry})];ids=dict(enumerate(ns));idx={n:j for j,n in ids.items()};params={n:len(defs[n]['parameters']) for n in ns};fp={n:[n+'.'+p for p in defs[n]['parameters']] for n in ns};profile=doc['context']['descriptors']['profile']
 check(profile in ('a3a-pair','a3b-pair','a4-pair') and params[entry]==1,'profile/entry arity')
 decl=doc['declarations'];decl=[tuple(a) for a in (decl.items() if isinstance(decl,dict) else decl)];choices=[('option',2),('order',3),('truth',2)]+sorted(decl);ci={a:i for i,(a,b) in enumerate(choices)}
 R=[];roots={};width={};seen_sites={};counter=0
 def row(n,s,op,ch=(),**kw):
  return dict(occ=s,site=n+'.'+s,literal=None,op=op,parent=0,position=0,definition=n,callee=None,arity=len(ch),binding=0,dest=0,formals='NULL',binder=0,choice=0,alt=0,arms=[],children=list(ch),**{})|kw
 R.append(row(entry,'entry','ENTRY'))
 for n in ns:
  d=defs[n];sites=d['sites'];P=params[n];V=0;T=0;dest={};owner={};locals_={};binders={};handles={};visiting=set();rulenames={}
  # Temporary placeholders are unique object keys, so physical binding
  # is independent of same display names and of equal payloads.
  def walk(s,env,v,t,port=None):
   check(s not in visiting and s in sites,'acyclic source row tree')
   visiting.add(s);key=object();port=key if port is None else port
   x=sites[s];k=x[0];ch=children(x);a=[];kw={}
   op={'prim':x[1].upper() if k=='prim' else '', 'case_of':'ANALYSIS'}.get(k,k.upper())
   if k=='local':
    check(x[1] in env and len(env[x[1]])==1,'lexical identity')
    locals_[key]=env[x[1]][0]
   elif k=='literal':kw['literal']=x[1]
   elif k=='let':
    j,v,t=walk(ch[0],env,v,t);a.append(j);binders[(key,0)]=P+v;v+=1;label=n+'.'+s
    j,v,t=walk(ch[1],env|{label:env.get(label,[])+[(key,0)]},v,t,port);a.append(j);kw['binding']=binders[(key,0)]
   elif k=='case_of':
    start_t=t;j,v,st=walk(ch[0],env,v,t);a.append(j);peakV,peakT=v,st;arms=[]
    for z,(tag,branch) in enumerate(x[3]):
     cell=P+v;label=n+'.'+s+'.b'+str(z);binders[(key,z)]=cell;arms.append((tag,cell,label))
     j,V2,T2=walk(branch,env|{label:env.get(label,[])+[(key,z)]},v+1,start_t,port);a.append(j);peakV=max(peakV,V2);peakT=max(peakT,T2)
    if x[4] is not None:
     j,V2,T2=walk(x[4],env,v,start_t,port);a.append(j);peakV=max(peakV,V2);peakT=max(peakT,T2)
    v,t=peakV,peakT;kw.update(choice=ci[x[2]],alt=len(arms),arms=arms)
   else:
    for c in ch:
     j,v,t=walk(c,env,v,t);a.append(j)
    if k=='call':kw.update(callee=x[1],formals='formals_'+str(idx[x[1]]),formal_names=fp[x[1]])
    elif k=='case':kw.update(choice=ci[x[1]],alt=x[2])
   if key is port:dest[key]=t;t+=1
   i=len(R);R.append(row(n,s,op,a,**kw));handles[key]=i;owner[key]=port
   for z,j in enumerate(a,1):R[j]['parent']=i;R[j]['position']=z
   visiting.remove(s);return i,v,t
  if 'rules' not in d:
   root,V,T=walk(d['root'],{p:[(None,k)] for k,p in enumerate(fp[n])},0,0)
  else:
   rootkey=object();ch=[];heads=[];V=T=0
   for k,z in enumerate(d['rules']):
    env={};nvar=0;head=[]
    for j,patt in enumerate(z['patterns']):
     tags=[];p=patt
     while p[0]=='con':
      tags.append((ci[p[1]],p[2]));p=p[3][0] if p[3] else None
      if p is None:break
     if p is None:head.append((tags,0,None))
     else:
      label=n+'.r'+str(k)+'.'+p[1];cell=P+nvar;nvar+=1;slot=(rootkey,k,j);binders[slot]=cell
      env[label]=env.get(label,[])+[slot];head.append((tags,cell,label))
    i,a,b=walk(z['body'],env,nvar,0,rootkey);ch.append(i);heads.append(head);V=max(V,a);T=max(T,b)
   dest[rootkey]=T;T+=1;root=len(R);handles[rootkey]=root;owner[rootkey]=rootkey
   R.append(row(n,'rules.','RULES',ch,choice=P,alt=len(ch),heads=heads))
   for z,j in enumerate(ch,1):R[j]['parent']=root;R[j]['position']=z
  roots[n]=root;width[n]=P+V+T
  for key,i in handles.items():
   R[i]['dest']=P+V+dest[owner[key]]
   if key in locals_:
    slot=locals_[key]
    if slot[0] is None:R[i]['binding']=slot[1]
    else:R[i]['binder']=handles[slot[0]];R[i]['binding']=binders[slot]
 first={};seen={}
 for i,r in enumerate(R):first[i]=seen.setdefault(r['site'],i)
 written=[seen[n+'.'+s] for n,d in defs.items() for s,x in d['sites'].items() if x[0]=='literal']
 called=any(r['op']=='CALL' and r['callee']==entry and i not in {j for j in tail_sites({'rows':R},roots[entry]) if R[j]['callee']==entry} for i,r in enumerate(R))
 bodies={}
 for k,n in reversed(list(ids.items())):
  if k or called:bodies[f'definition_{k}']=(width[n],None,None)
 bodies['root']=(width[entry],None,None)
 formal={n:fp[n] for n in {r['callee'] for r in R if r['op']=='CALL'}}
 m=dict(rows=R,roots=roots,ids=ids,params=params,formal=formal,bodies=bodies,profile=profile,entry=entry,binder=fp[entry][0],subject=None,decl=decl,choices=choices,first=list(first.values()),written=written,caps=None,ruled=[roots[n] for n in ns if R[roots[n]]['op']=='RULES'],groups={},source_parameters={n:d['parameters'] for n,d in defs.items()})
 bind_source(doc,m,derive=True)
 if screened:
  sites=screen_sites(m)
  check(len(sites)<=1,'multiple live analysis sites')
  if sites:m['screen']='analysis as a live primitive operand at '+next(iter(sites))
 else:unscreened(m)
 local_shape(m,doc);plans(m,derive=True);certify(m)
 return m

def presentation_order(raw,m):
 # Strictly a permutation of exactly the already generated bodies.
 # Not a single row, cell, capacity, origin, action or value is copied.
 names=[x.decode() for x in re.findall(rb'^static __attribute__\(\(noinline(?:,unused)?\)\) (?:bool|m1_status) (definition_[0-9]+|root)\(',raw,re.M)]
 check(len(names)==len(set(names)) and set(names)==set(m['bodies']),'body presentation order')
 m['bodies']={n:m['bodies'][n] for n in names}
 return m

def screen_sites(m):
 R=m['rows'];todo=[m['entry']];seen=set();hits=set()
 primitive=set('ADD SUB COMPARE MUL DIVMOD SHL SHR AND OR XOR GET LENGTH'.split())
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);i=m['roots'][n];r=R[i]
  if r['op']=='RULES':
   work=[]
   for a,h in zip(r['children'],r['heads']):
    work.append(a)
    if all(not tags and label is not None for tags,_,label in h):break
  else:work=[i]
  while work:
   j=work.pop();r=R[j];work.extend(r['children'])
   if r['op']=='CALL':todo.append(r['callee'])
   if r['op'] in primitive:
    for a in r['children']:
     while R[a]['op']=='LET':a=R[a]['children'][1]
     if R[a]['op']=='ANALYSIS':hits.add(R[a]['site'])
 return hits
