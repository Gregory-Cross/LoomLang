"""Predict from checked C before reading archived records. Safe digest-only report."""
import sys,json,pathlib,hashlib,collections,csv,lzma,time
q=pathlib.Path(sys.argv[1]);sys.path[:0]=[str(q/'delivery/code'),str(q/'tree/compiler/m2/machine')]
import reader,static_plus,machine,a1_emit
h=lambda b:hashlib.sha256(b).hexdigest()
def diff(a,b,path=''):
 if type(a)!=type(b):return path+' [type]'
 if isinstance(a,dict):
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:return path+'/'+k+' [presence]'
   z=diff(a[k],b[k],path+'/'+k)
   if z:return z
 elif isinstance(a,list):
  if len(a)!=len(b):return path+' [length]'
  for i,(x,y) in enumerate(zip(a,b)):
   z=diff(x,y,path+'/'+str(i))
   if z:return z
 elif a!=b:return path+' [value]'
def compare(a,b):
 if a==b:return 'exact',len(a.splitlines())
 aa=a.splitlines(keepends=True);bb=b.splitlines(keepends=True)
 for i,(x,y) in enumerate(zip(aa,bb),1):
  if x!=y:return diff(json.loads(x),json.loads(y)) or 'serialization',i
 return 'line-count',min(len(aa),len(bb))+1
def pred(raw,emitter=a1_emit):
 d=json.loads(raw)
 if any('rules' in df for df in d['program']['definitions'].values()):raise reader.Outside('ruled definition outside inherited reader')
 b,_=emitter.emit(raw,'production');m=static_plus.check(reader.read(b,d),d)
 # Machine only uses C-derived parameter names; original AST used for separate source binding, then removed.
 d2=dict(d);d2['program']={'entry':m['entry'],'definitions':{m['entry']:{'parameters':[m['binder'].split('.',1)[1]]},**{n:{'parameters':[x.split('.',1)[1] for x in names]} for n,names in m['formal'].items()}}}
 ma=machine.Machine(m,d2);_,end,sample,n=ma.run()
 return d,b,{obs:ma.printer.render(obs,end,sample) for obs in ['ordinary','linked-exact']},n
def main():
 t=q/'tree/compiler/m2/editions/E4/tests';items=(t/'starts.jsonl').read_bytes().split(b'\n')
 if not items[-1]:items.pop()
 idx=list(csv.DictReader((t/'SET.tsv').open(),delimiter='\t'))
 assert len(idx)==len(items)
 for i,raw in zip(idx,items):assert i['sha256']==h(raw+b'\n'),i['name']
 # First generate immutable predictions and digests; raw private predicted records scratch only.
 ledger=[];preds={};stats=collections.Counter()
 for i,raw in zip(idx,items):
  name=i['name'];stats['starts']+=1
  try:
   d,b,records,n=pred(raw);stats['model-start']+=1
   for obs,rec in records.items():
    preds[name,obs]=rec;ledger.append(dict(name=name,observer=obs,start_sha=h(raw),text_sha=h(b),pred_sha=h(rec),pred_bytes=len(rec),steps=n))
  except Exception as e:
   reason=(type(e).__name__+': '+str(e))[:180];stats['unsupported-start']+=1;ledger.append(dict(name=name,start_sha=h(raw),status='outside-or-incomplete',reason=reason))
 out=q/'panel';p=out/'archive-predictions.jsonl';p.write_text(''.join(json.dumps(x)+'\n' for x in ledger));print('predictions frozen',h(p.read_bytes()),len(ledger),dict(stats),flush=True)
 ex={(x['name'],x['observer']):x for x in csv.DictReader((t/'expected.tsv').open(),delimiter='\t')};seen=set();dif=collections.Counter();outrows=[]
 with lzma.open(t/'records.jsonl.xz','rt',encoding='utf8') as f:
  for L in f:
   name,obs,txt=json.loads(L);r=txt.encode();key=(name,obs);e=ex[key];assert h(r)==e['sha256'] and len(r)==int(e['bytes']);seen.add(key)
   stats['archive-verified']+=1
   if key not in preds:continue
   p=preds[key];why,line=compare(p,r)
   if int(e['exit'])!=0:why='model on refused document'
   stats['exact' if why=='exact' else 'different']+=1
   if why=='exact':stats['exact-lines']+=line
   else:dif[why]+=1
   outrows.append(dict(name=name,observer=obs,expected_sha=h(r),pred_sha=h(p),expected_bytes=len(r),pred_bytes=len(p),first=line,reason=why))
 assert seen==set(ex)
 (q/'panel/archive-results.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in outrows))
 print('counts',dict(stats),'differences',dict(dif),flush=True)
if __name__=='__main__':main()
