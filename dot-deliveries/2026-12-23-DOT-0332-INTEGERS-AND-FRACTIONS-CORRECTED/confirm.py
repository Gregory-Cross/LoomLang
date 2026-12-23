from native import *
from panel import frac,oracle
from prices import oldmul,newmul
def confirmations():
 ex=json.loads((D/'common-factor-extra.json').read_bytes());items=[]
 for x in ex:
  if (x['h'],x['target']) not in [(8,[3,5]),(32,[13,21])]:continue
  p=unpack(x['payload']);claim=tuple(unpack(y) for y in x['claim']);op=x['op']
  for tag,pp in [(op,p),('check'+op,p+claim)]:
   items.append(('fraction','F',tag,pp,f"common-{x['h']}-{tag}"))
 for var in 'OUEF':
  for i,(op,args) in enumerate([('mul',(3,2**127)),('mul',(2**127,3)),('mul',(7,8)),('check',(16,16,1,0))]):
   items.append(('integer',var,op,tuple(map(z,args)),f'place-{var}-{i}'))
 for i,(op,p) in enumerate([('mul',(z(0),Case('zrow',0,(5,)))),('cmp',(Case('zrow',1,()),z(1))),('check',(z(3),z(1),Case('zrow',0,()),z(0)))]):
  items.append(('integer','E',op,p,f'place-E-wrong{i}'))
 out=[];docs={}
 for kind,var,op,p,key in items:
  doc=docs.setdefault((kind,var),graph(kind,var));cmd=command(kind,op,p);want=oracle(kind,cmd);got,m=model(doc,cmd);assert got==want
  raw=encode(make_start(doc,cmd,m.W,m.C,key,kind,var));out.append(dict(kind=kind,variant=var,op=op,key=key,cmd=pack(cmd),expected=pack(want),shown=display(want) if type(want)!=int else want,W=m.W,C=m.C,E=m.E,bytes=len(raw),sha256=sha(raw)))
 (D/'confirm-predictions.jsonl').write_bytes(b''.join(encode(r) for r in out))
 bad=[];n=0
 for b in range(2,129):
  for a in range(1,b):
   o=oldmul(a,b);v=newmul(a,b);n+=1
   if not(v[0]<o[0] and v[1]<o[1]):bad.append(dict(a=a,b=b,old=o,new=v))
 (D/'exploratory-swap-counterexamples.jsonl').write_bytes(b''.join(encode(r) for r in bad))
 print('confirm frozen',len(out),sha((D/'confirm-predictions.jsonl').read_bytes()),'exploratory',n,len(bad))
def run():
 rows=list(map(json.loads,(D/'confirm-predictions.jsonl').read_text().splitlines()));docs={}
 with (D/'confirm-native.jsonl').open('x',buffering=1) as f:
  for r in rows:
   kind,var=r['kind'],r['variant'];doc=docs.setdefault((kind,var),graph(kind,var))
   raw=encode(make_start(doc,unpack(r['cmd']),r['W'],r['C'],r['key'],kind,var))
   assert len(raw)==r['bytes'] and sha(raw)==r['sha256']
   with LOCK.open('ab') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    start=time.monotonic();code=None;fault=None
    with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
     try:
      child=subprocess.run([str(EXE),'DOT0332/'+r['key'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=4.8,preexec_fn=limits,check=False);code=child.returncode
     except subprocess.TimeoutExpired:fault='timeout'
     except OSError as ex:fault='launch-'+str(ex.errno)
     out=read(o,True);err=read(e)
     if out['bytes']>CAP or err['bytes']>CAP:fault='stream-cap'
     if code is not None and code<0 and not fault:fault='signal-'+str(-code)
     if code==4 and not fault:fault='storage-exhaustion'
     pp=out.pop('projections');p=pp[0] if len(pp)==1 else None;value=p.get('result') if p else None
     good=code==0 and not fault and not err['bytes'] and out['pre']==0 and out['parse_error'] is None and len(pp)==1 and 'result' in p and value==r['shown'] and out['paid']==out['cumulative']==[r['W'],r['C']] and out['E']==r['E']
     f.write(json.dumps(dict(key=r['key'],kind=kind,variant=var,op=r['op'],doc_sha256=sha(raw),result=value,stdout=out,stderr=err,exit=code,incomplete=fault,wall_s=round(time.monotonic()-start,5),passed=good),separators=(',',':'),ensure_ascii=False)+'\n')
   time.sleep(.015)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='run':run()
 else:confirmations()
