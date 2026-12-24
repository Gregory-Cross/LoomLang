"""Independent E3-d/E4-a subset for observed reader omissions. Does not claim full admission."""
import json,sys,pathlib,csv,lzma,hashlib
from collections import Counter
def canon(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
def document_pool(d):
 pool=d['pool'];memo={};busy=set()
 def walk(k):
  if k in memo:return memo[k]
  if k in busy:raise ValueError('cyclic pool')
  busy.add(k);v=pool[k]
  if type(v)==int and v>=0:e=('n',v)
  elif type(v)==list and v and v[0]=='natural':
   _,w,s=v;assert type(w)==int and type(s)==str and w==len(s) and w>=1 and set(s)<=set('01') and (s[-1]=='1' or s=='0'),'noncanonical natural'
   e=('n',int(s[::-1],2))
  elif type(v)==list and v[0]=='tuple':e=('t',tuple(walk(k) for k in v[1]))
  elif type(v)==list and v[0]=='case':e=('c',*v[1:4],walk(v[4]))
  else:raise ValueError('pool shape')
  busy.remove(k);memo[k]=e;return e
 for k in pool:walk(k)
 assert len(set(memo.values()))==len(pool),'duplicate pool content'
def grounds(d,obs):
 out=[];c=d['context'];defs=d['program']['definitions'];entry=d['program']['entry'];sel=d['selection'];pool=d['pool'];choice={'option':2,'order':3,'truth':2};decl=d['declarations']
 choice.update(decl if type(decl)==dict else dict(decl))
 def add(category,cause,locus,**extras):
  out.append(dict(category=category,cause=cause,detail=cause,phase='pre-entry',locus=locus,subject={'kind':'program','program':c['program']},**extras))
 if not {'W','C'}<=set(d['grant']):add('configuration','missing-required-grant',dict(kind='export',export=c['export']))
 if obs=='linked-exact':
  f,s,v=sel;locus=dict(kind='selection',selection=sel)
  if v==0:add('configuration','visit-zero',locus)
  if f not in defs or s!='entry' and s not in defs[f]['sites']:add('configuration','unknown-occurrence',locus)
  elif s=='entry' and f!=entry or s!='entry' and defs[f]['sites'][s][0] in ('let','case_of'):add('admission','structural-selection',locus)
 def root(k,locus,path=()):
  v=pool[k];path=(*path,k)
  if type(v)==list and v[0]=='tuple':
   for j in v[1]:root(j,locus,path)
  elif type(v)==list and v[0]=='case':
   _,ch,count,alt,p=v;detail=dict(alternative=alt,catalogue_reference=k,choice=ch,count=count,path=list(path))
   if ch not in choice or choice[ch]!=count:add('admission','choice-descriptor-outside-program',locus,**detail)
   if alt>=count:add('admission','root-case-number-out-of-range',locus,**detail)
   root(p,locus,path)
 for handle in d['offered']:
  if handle not in d['admissions']:add('admission','unadmitted-handle',dict(kind='handle',admission_map=c['admission_map'],offered=d['offered']))
  else:k=d['admissions'][handle];root(k,dict(kind='input',handle=handle,reference=k))
 for f,df in defs.items():
  for s,x in df['sites'].items():
   if x[0]=='literal':k=x[1];root(k,dict(kind='literal',definition=f,occurrence=s,site=f+'.'+s,reference=k))
 seen=set()
 def builtin(k):
  if k in seen:return
  seen.add(k);root(k,dict(kind='builtin',reference=k))
 for k in dict.fromkeys(d['builtin_pool']):builtin(k)
 return out
def predict(d,obs):
 try:document_pool(d)
 except (ValueError,AssertionError,KeyError,TypeError):return (2,b'')
 g=grounds(d,obs)
 if len(g)>1:return (2,b'')
 if len(g)==1:return (0,canon(dict(batch=d['batch'],start=d['start'],observer=obs,kind='pre-entry',report=g[0])))
 return None
def main():
 q=pathlib.Path(sys.argv[1]);p=q/'tree/compiler/m2/editions/E4/tests';idx=list(csv.DictReader((p/'SET.tsv').open(),delimiter='\t'));docs=[json.loads(r) for r in (p/'starts.jsonl').read_bytes().split(b'\n') if r]
 names={'report-unknown','report-visit-zero','report-literal-number','report-listed-undeclared','two-arms','report-structural','refuses-zero-in-two-digits','refuses-equal-contents'}
 predictions={}
 for row,d in zip(idx,docs):
  if row['name'] in names:
   for o in ('ordinary','linked-exact'):
    x=predict(d,o)
    if x is not None:predictions[row['name'],o]=x
 expected={(x['name'],x['observer']):x for x in csv.DictReader((p/'expected.tsv').open(),delimiter='\t')}
 result=[]
 for (n,o),(exit,b) in predictions.items():
  x=expected[n,o];s=hashlib.sha256(b).hexdigest();result.append(dict(name=n,observer=o,exit=exit,bytes=len(b),sha256=s,match=int(x['exit'])==exit and int(x['bytes'])==len(b) and x['sha256']==s))
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
