"""Exact order/price skeleton and conservative content-reference comparison of retained paired streams."""
from bank import *
from replay import capname,sk,selector
import collections,fcntl,re
REF_KEYS={'reference','obtained_reference','argument_reference','result_reference','subject_reference','returned_reference','source_reference','payload_reference','index','tuple','admitted_input','canonical_zero','left_reference','right_reference'}
REF_LISTS={'slots','argument_references','operand_references','references'}
DROP={'interned','alias_of_staged_child'} # expressly old-name/interner differences only.
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def token(x):return sha(canonical(x).encode())
def named(x):return type(x)==list and len(x)==2 and x[0] in ('formed','canonical','builtin')
class Normalizer:
 def __init__(self,doc):
  self.refs={};self.unresolved=collections.Counter();self.alias_conflicts=[];self.dropped=collections.Counter();self.ordinal=0
  pool=doc['pool']
  def h(v):
   if type(v)==int:return token(['natural',v])
   if isinstance(v,Case):return token(['case',v.ch,v.j,h(v.v)])
   return token(['tuple',*[h(x) for x in v]])
  for k in pool:self.refs[canonical(k)]=h(poolval(pool,k))
  self.refs[canonical(['canonical','natural-zero'])]=h(0);self.refs[canonical(['builtin','empty-tuple'])]=h(());self.refs[canonical(['builtin','none'])]=h(Case('option',0,()))
 def bind(self,ref,d):
  k=canonical(ref)
  if k in self.refs and self.refs[k]!=d:self.alias_conflicts.append({'line':self.ordinal,'name':ref,'reason':'same name different content'})
  self.refs[k]=d
 def get(self,ref,expected=True):
  k=canonical(ref)
  if k in self.refs:return self.refs[k]
  if expected:self.unresolved[k]+=1
  return None
 def stage(self,s,event):
  # establish all child references before tuple for divmod.
  for c in s.get('natural_stages',[]):
   if 'reference' in c and 'natural' in c:self.bind(c['reference'],token(['natural',int(c['natural'])]))
  if 'reference' not in s:return
  ref=s['reference']
  if 'natural' in s:self.bind(ref,token(['natural',int(s['natural'])]));return
  if event=='length' and 'arity' in s:self.bind(ref,token(['natural',s['arity']]));return
  h=s.get('header');slots=s.get('slots')
  if type(h)==dict and type(slots)==list:
   child=[self.get(k) for k in slots]
   if None in child:return
   if h.get('kind')=='tuple':self.bind(ref,token(['tuple',*child]))
   elif h.get('kind')=='case' and len(child)==1:self.bind(ref,token(['case',h.get('choice'),h.get('alternative'),child[0]]))
 def transform(self,v,key=None):
  if named(v) or key in REF_KEYS and (type(v)==str or named(v)):
   h=self.get(v)
   return ['content',h] if h is not None else ['unresolved',v]
  if type(v)==list:
   if key in REF_LISTS:
    out=[]
    for x in v:
     if type(x)==str or named(x):
      h=self.get(x);out.append(['content',h] if h is not None else ['unresolved',x])
     else:out.append(self.transform(x))
    return out
   return [self.transform(x) for x in v]
  if type(v)==dict:
   out={}
   for k,x in v.items():
    if k in DROP:self.dropped[k]+=1;continue
    out[k]=self.transform(x,k)
   return out
  return v
 def one(self,row):
  self.ordinal+=1
  if row['kind']=='private-event':
   for f in row.get('fragments',[]):
    if f.get('phase')=='Stage':self.stage(f,row['event'])
  return self.transform(row)
def diff(a,b,path='$',cap=8):
 if cap<=0:return []
 if type(a)!=type(b):return [{'path':path,'patched':a,'peer':b}]
 if type(a)==dict:
  out=[]
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:out.append({'path':path+'.'+k,'patched':a.get(k,'<absent>'),'peer':b.get(k,'<absent>')})
   else:out.extend(diff(a[k],b[k],path+'.'+k,cap-len(out)))
   if len(out)>=cap:break
  return out
 if type(a)==list:
  if len(a)!=len(b):return [{'path':path+'.length','patched':len(a),'peer':len(b)}]
  out=[]
  for i,(x,y) in enumerate(zip(a,b)):
   out.extend(diff(x,y,path+'['+str(i)+']',cap-len(out)))
   if len(out)>=cap:break
  return out
 return [] if a==b else [{'path':path,'patched':a,'peer':b}]
def clip(x):
 v=canonical(x)
 if len(v)>900:return {'summary_chars':len(v),'sha256':sha(v.encode()),'prefix':v[:400]}
 return x
def compare(r,x,y):
 doc=json.loads(raw(r));A=Normalizer(doc);B=Normalizer(doc)
 h1=hashlib.sha256();h2=hashlib.sha256();K1=hashlib.sha256();K2=hashlib.sha256();d1=[];d2=[];n1=n2=0;classes={};name_example=None
 import itertools
 with x.open('rb') as f,y.open('rb') as g:
  for i,(a,b) in enumerate(itertools.zip_longest(f,g),1):
   if a is None or b is None:
    if not d1:d1=[dict(line=i,path='line-count',patched=a is not None,peer=b is not None)]
    if not d2:d2=d1.copy()
   else:
    a=json.loads(a);b=json.loads(b)
    va,vb=A.one(a),B.one(b);ka,kb=sk(a),sk(b)
    h1.update((canonical(va)+'\n').encode());h2.update((canonical(vb)+'\n').encode());K1.update((canonical(ka)+'\n').encode());K2.update((canonical(kb)+'\n').encode())
    if va!=vb and len(classes)<80:
     for z in diff(va,vb,cap=24):
      path=re.sub(r'\[\d+\]','[]',z['path']);key=(a.get('event',a.get('transition',a['kind'])),path)
      if key not in classes:
       classes[key]={'class':list(key),'line':i,'site':a.get('site'),**{k:clip(v) for k,v in z.items()}}
      if len(classes)>=80:break
    if name_example is None and a['kind']==b['kind']=='private-event':
     sa=next((f for f in a.get('fragments',[]) if f.get('phase')=='Stage' and f.get('interned') is True),None)
     sb=next((f for f in b.get('fragments',[]) if f.get('phase')=='Stage'),None)
     if sa and sb and 'reference' in sa and 'reference' in sb and sa['reference']!=sb['reference']:
      h=A.get(sa['reference'],False);j=B.get(sb['reference'],False)
      if h is not None and h==j:name_example={'line':i,'site':a.get('site'),'patched':sa['reference'],'peer':sb['reference'],'content_sha':h}
    if va!=vb and not d1:
     d1=[dict(line=i,site=a.get('site'),event=a.get('event'),**{k:clip(v) for k,v in d.items()}) for d in diff(va,vb)]
    if ka!=kb and not d2:d2=[dict(line=i,site=a.get('site'),event=a.get('event'),**{k:clip(v) for k,v in d.items()}) for d in diff(ka,kb)]
   n1+=a is not None;n2+=b is not None
 return dict(card=r['card'],kind=r['kind'],key=r['key'],observer=r['observer'],lines=[n1,n2],full_name_normalized_match=not d1 and not A.unresolved and not B.unresolved and not A.alias_conflicts and not B.alias_conflicts,skeleton_match=not d2,first_normalized_differences=d1,first_skeleton_differences=d2,unresolved=[list(A.unresolved.items())[:10],list(B.unresolved.items())[:10]],unresolved_count=[sum(A.unresolved.values()),sum(B.unresolved.values())],alias_conflicts=[A.alias_conflicts[:5],B.alias_conflicts[:5]],discarded_name_markers=[dict(A.dropped),dict(B.dropped)],normalized_sha=[h1.hexdigest(),h2.hexdigest()],difference_classes=list(classes.values()),reused_name_example=name_example)
def main():
 ids={id(r):r for r in lines(D,'PLAN-*.jsonl')}
 xx={id(r):r for r in lines(D,'PATCHED-RUNS-*.jsonl')};yy={id(r):r for r in lines(D,'PEER-RUNS-*.jsonl')}
 folder=D.parent/'captures'
 for k in sorted(set(xx)&set(yy),key=lambda k:ids[k]['price'][2]):
  r=ids[k]
  a=folder/capname(r,'patched');b=folder/capname(r,'peer')
  if not a.exists() or not b.exists():continue
  if xx[k]['outcome']!='return' or yy[k]['outcome']!='return':continue
  with open(pathlib.Path(__import__('os').environ['LOOM_LOCK']),'a+b') as lk:
   fcntl.flock(lk,fcntl.LOCK_EX);v=compare(r,a,b)
  v['patched_sha']=xx[k]['stdout_sha'];v['peer_sha']=yy[k]['stdout_sha'];v['old_peer_hash_matches']=yy[k]['stdout_sha']==r.get('peer_sha')
  with (D/'RECORD-COMPARISON.jsonl').open('a') as f:f.write(canonical(v)+'\n')
  print(k,'skeletal',v['skeleton_match'],'normalized',v['full_name_normalized_match'],'unresolved',v['unresolved_count'],'first-diff',v['first_normalized_differences'][:1],flush=True)
if __name__=='__main__':main()
