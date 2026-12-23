from pathlib import Path
import json,hashlib,resource,fcntl,subprocess,tempfile,time,copy
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest();enc=lambda a:(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n').encode()
base=json.loads((P/'documents/a-grant-of-2-to-the-128-pays-one.json').read_bytes());base['grant']={'W':99,'C':99}
d=copy.deepcopy(base);d['start']='M20-two-site';d['pool']={'n':3,'c':['case','a',2,0,'n']};d['admissions']={'h':'c'};d['declarations']=[['a',2]];d['program']['definitions']['d']={'parameters':['p'],'sites':{'x':['local','d.p'],'a':['prim','add',['x','x']]},'root':'a'};d['selection']=['d','a',1]
e=copy.deepcopy(base);e['start']='M30-one-site';e['program']['entry']='interned';e['program']['definitions']={'interned':{'parameters':['p'],'sites':{'x':['local','interned.p']},'root':'x'}};e['selection']=['interned','entry',1]
D=P/'new-witnesses';D.mkdir(exist_ok=False);B=R/'workshop-base356/build/evaluator';assert sha(B.read_bytes())==json.load(open(P/'NATIVE-BINDINGS.json'))['binary_sha256'];rows=[]
def limit():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8<<20,8<<20))
for doc in (d,e):
 name=doc['start'];raw=enc(doc);(D/(name+'.json')).write_bytes(raw)
 for o in ('ordinary','linked-exact'):
  with (R/'loom-workshop-r5/build.lock').open('ab') as l,tempfile.TemporaryFile() as so,tempfile.TemporaryFile() as se:
   fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();failure=None;rc=None
   try:rc=subprocess.run([str(B),doc['batch']+'/'+name,o,'program-stdin',str(len(raw))],input=raw,stdout=so,stderr=se,timeout=12,preexec_fn=limit).returncode
   except subprocess.TimeoutExpired:failure='timeout'
   if so.tell()>=8<<20 or se.tell()>=8<<20:failure='stream-cap'
   so.seek(0);se.seek(0);out,err=so.read(),se.read();dt=time.monotonic()-t
  record=dict(name=name,observer=o,exit=rc,cap=failure,sha256=sha(out),bytes=len(out),stderr=err.decode('utf8','replace'),seconds=dt,input_sha256=sha(raw));(D/(name+'-'+o+'.jsonl')).write_bytes(out)
  if failure is None and rc==0 and not err:
   ls=[json.loads(x)for x in out.split(b'\n')if x];p=ls[-1]['projection'];ev=next(x for x in ls if x['kind']=='private-event' and x['occurrence']==('a' if name.startswith('M20') else 'entry'));paid=[x for x in ls if x['kind']=='private-event'][-1]['committed_pair'];cpy=copy.deepcopy(ev)
   if name.startswith('M20'):
    assert p['result']=='option.0(⟨⟩)' and paid==[6,0] and ev['fragments'][0]['operand_headers'][0]['contribution']==1 and ev['fragments'][0]['operand_headers'][1]['contribution']==1;cpy['fragments'][0]['operand_headers'][0]['contribution']=2
    if o=='linked-exact':assert p['selected_debit']==[3,0] and p['available']==[93,99]
   else:
    assert p['result']==1 and paid==[2,0] and ev['definition']=='interned';cpy['definition']='interned-wrong'
    if o=='linked-exact':assert p['selected_debit']==[1,0] and p['available']==[98,99]
   old=(json.dumps(ev,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode();new=(json.dumps(cpy,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode();assert old in out and old!=new;mut=out.replace(old,new,1);assert sha(mut)!=sha(out);(D/(name+'-'+o+'-mutated-copy.jsonl')).write_bytes(mut);record.update(status='MATCH',paid=paid,projection=p,mutated_sha256=sha(mut))
  else:record['status']='INCOMPLETE' if failure else 'DIFF'
  rows.append(record);print(name,o,record['status'],flush=True)
(P/'NEW-WITNESSES.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1)+'\n')
