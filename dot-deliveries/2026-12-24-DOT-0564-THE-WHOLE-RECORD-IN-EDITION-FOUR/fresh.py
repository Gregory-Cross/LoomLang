"""Fresh 1000 starts, fixed seven C images. Use exact compiled C supplemental oracle,
not the unavailable last-form reference build."""
import sys,json,pathlib,hashlib,subprocess,tempfile,collections,os,random,time
q=pathlib.Path(sys.argv[1]);sys.path[:0]=[str(q/'delivery/code'),str(q/'tree/compiler/m2/machine')]
import reader,static_plus,machine,a1_emit,a1_bundle
from panel import pred,compare,h
OPS=['mul','divmod','shl','shr','and','or','xor']
def draw(i):
 rng=random.Random(5641000+i);op=OPS[i%7];x=rng.choice([0,1,2,3,7,31,rng.randrange(1,256),rng.getrandbits(60)]);y=rng.choice([0,1,2,3,7,17,rng.randrange(1,32),rng.getrandbits(64)])
 if op=='shl' and x!=0:y=rng.choice([0,1,2,3,7,17,31,63,2**65])
 pool={'zero':0,'one':1}
 def val(n):
  for k,v in pool.items():
   if v==n:return k
  k='v'+str(len(pool));pool[k]=n;return k
 left=val(x);right=val(y)
 if i%17==0:left='unit';pool[left]=['tuple',[]]
 if i%23==0:right='unit';pool[right]=['tuple',[]]
 pool['pair']=['tuple',[left,right]]
 sites={'p':['local','d.x'],'z':['literal','zero'],'a':['get','p','z'],'q':['local','d.x'],'o':['literal','one'],'b':['get','q','o'],'r':['prim',op,['a','b']]}
 W,C=10**7,10**6;sched='no-external-interruption'
 # Entry1, operand local/literal twice, get widths1 each work3 => total11
 arm=(i//7)%8
 if arm==1:W=11
 elif arm==2:C=0
 elif arm in (3,4,5):sched={'selection':['d','r',1],'after':['before-quote','hold','commit'][arm-3],'cause':'fresh'}
 elif arm==6:W=12;C=1
 elif arm==7:W=100;C=10
 return dict(batch='Dot564-fresh',start=f'f{i}',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule=sched,scope='serial-root'),pool=pool,admissions={'h':'pair'},offered=['h'],builtin_pool=[],grant={'W':W,'C':C},declarations=[],program={'entry':'d','definitions':{'d':{'parameters':['x'],'sites':sites,'root':'r'}}},selection=['d','r',1])
def raw(d):return (json.dumps(d,separators=(',',':'))+'\n').encode()
def compile_images():
 out=q/'native';out.mkdir(exist_ok=True);m={}
 for i,op in enumerate(OPS):
  d=draw(i);src,meta=a1_bundle.bundle(raw(d),'production',None,0)
  t=out/op;t.mkdir(exist_ok=True)
  for p,b in src.items():(t/p).write_bytes(b)
  cmd=['gcc','-std=c11','-O0','-fno-inline','-fno-lto','-Wall','-Wextra','-Werror','-isystem',str(q/'tree/compiler/m2/editions/E3/tests/linux'),*map(str,t.glob('*.c')),'-o',str(t/'image')]
  cc=subprocess.run(cmd,capture_output=True,timeout=45)
  m[op]=dict(exit=cc.returncode,stderr=cc.stderr.decode()[-500:].replace(str(q),'q0564'),source=h(src['program.c']))
  if not cc.returncode:m[op]['binary']=h((t/'image').read_bytes())
 print(json.dumps(m,indent=2))
def child(exe,wire):
 with tempfile.TemporaryFile() as ready,tempfile.TemporaryFile() as live:
  env={'LOOM_M1_READY':str(ready.fileno()),'LOOM_M2_LIVE':str(live.fileno()),'LOOM_M2_CHALLENGE':'00112233445566778899aabbccddeeff'}
  p=subprocess.run([str(exe)],input=wire,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,pass_fds=(ready.fileno(),live.fileno()),timeout=10)
  live.seek(0)
  try:r=json.load(live);balanced=r['evidence']=='ok' and r['blocks_allocated']==r['blocks_freed'] and r['owners_acquired']==r['owners_released']
  except Exception:balanced=False
  return p.returncode,p.stdout,balanced,len(p.stderr)
def main(lo,hi):
 stats=collections.Counter();rows=[]
 for i in range(lo,hi):
  d=draw(i);rb=raw(d);op=OPS[i%7];e=q/'native'/op/'image'
  try:
   _,b,pre,n=pred(rb)
   # actual image shared only if emitted complete C byte equality to first representative
   original=a1_emit.emit(raw(draw(i%7)),'production')[0]
   assert b==original,'compiled image text changed; not reusable'
  except Exception as ex:
   stats['model-outside']+=1;rows.append(dict(i=i,status='outside',reason=str(ex)[:160]));continue
  for obs,r in pre.items():
   row=dict(i=i,observer=obs,start=h(rb),text=h(b),pred=h(r),pred_bytes=len(r),steps=n)
   try:
    wire=a1_emit.prepare(rb,obs)[1];code,got,balanced,err=child(e,wire)
    why,line=compare(r,got) if got else ('no-output',0)
    if code or not balanced or err:why='incomplete-or-refused:'+str(code)
    stats['exact' if why=='exact' else 'different-or-incomplete']+=1
    row.update(status=why,first=line,native=h(got),native_bytes=len(got),exit=code,closed=balanced,stderr_bytes=err)
   except Exception as ex:stats['native-unknown']+=1;row.update(status='native-unknown',reason=str(ex)[:100].replace(str(q),'q0564'))
   rows.append(row)
 print(lo,hi,dict(stats),flush=True)
 (q/'panel'/f'fresh-{lo}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
if __name__=='__main__':
 if sys.argv[2]=='build':compile_images()
 else:main(int(sys.argv[2]),int(sys.argv[3]))
