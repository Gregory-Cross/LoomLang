"""Frozen starts drawn with sharing; original output vs new writer and reconstructed stream."""
import random,json,copy,sys,os,time,hashlib,collections,pathlib,resource,gzip,base64
import candidate as M, baseline as B
D=pathlib.Path(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
# Python 3.11+ default max decimal conversion digits isn't a language limit.
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
def sha(x):return hashlib.sha256(x).hexdigest()
def doc(label,n=1):
 return {'batch':'Table448','start':label,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'admissions':{'h':'v'},'pool':{'v':n,'empty':['tuple',[]]},'builtin_pool':['empty'],'declarations':[['a',2]],'offered':['h'],'grant':{'W':1000000,'C':1000000},'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'root','sites':{}}}},'selection':['d','entry',1]}
class Build:
 def __init__(self,label,n=1):
  self.d=doc(label,n);self.defn=self.d['program']['definitions']['d'];self.s=self.defn['sites']
 def add(self,x):
  k='z'+str(len(self.s));self.s[k]=x;return k
 def reserved(self):
  k='z'+str(len(self.s));self.s[k]=None;return k
 def local(self,b):return self.add(['local',b])
 def tuple(self,cs):return self.add(['tuple',cs])
 def case(self,c):return self.add(['case','a',0,c])
 def bind(self,f,body): # placeholder before init and body; name unique
  k=self.reserved();i=f();j=body('d.'+k);self.s[k]=['let',i,j];return k
 def chain(self,b,levels,width,case_at=False,tail=None):
  if levels==0:return tail(b) if tail else self.local(b)
  return self.bind(lambda:self.case(self.local(b)) if case_at and levels%2==0 else self.tuple([self.local(b) for _ in range(width)]),lambda new:self.chain(new,levels-1,width,case_at,tail))
 def finish(self,r):
  self.defn['root']=r;return self.d
def randoms():
 r=random.Random(448)
 for i in range(2000):
  b=Build(f'draw{i:04}',r.getrandbits(r.randrange(1,80)))
  k=r.randrange(2,7);w=r.choice([2,2,3]);kind=i%5
  if kind==0:out=b.chain('d.p',k,w)
  elif kind==1:out=b.chain('d.p',k,w,True)
  elif kind==2:out=b.chain('d.p',k,w,True,lambda ref:b.tuple([b.local(ref),b.local('d.p'),b.local(ref)]))
  elif kind==3:out=b.bind(lambda:b.chain('d.p',k,2),lambda a:b.bind(lambda:b.chain('d.p',k,2),lambda z:b.tuple([b.local(a),b.local(z),b.local(a)])))
  else:out=b.chain('d.p',k,2,False,lambda ref:b.case(b.tuple([b.local(ref),b.local(ref)])))
  d=b.finish(out)
  # Cut control among fully formed siblings; majority return.
  if i%37==0:d['grant']['W']=r.randrange(0,12)
  if i%53==0:d['context']['schedule']={'selection':['d','entry',1],'after':'commit','cause':'panel'}
  yield d
def curated():
 for i in range(60):
  b=Build(f'fixed{i:02}',0 if i%4==0 else 2**(i+2)-1)
  if i<12:root=b.chain('d.p',i%6+1,2,i%3==0)
  elif i<20:root=b.bind(lambda:b.tuple([b.local('d.p'),b.local('d.p')]),lambda a:b.bind(lambda:b.tuple([b.local('d.p'),b.local('d.p')]),lambda c:b.tuple([b.local(a),b.local(c),b.local(a)])))
  elif i<25:root=b.tuple([b.tuple([]),b.case(b.tuple([])),b.local('d.p')])
  elif i<32:
   b.d['pool']['v']=2**(128*(i-24))-1;root=b.chain('d.p',2,2)
  elif i<38:
   # failure ordered roots share same body, including a repeat and a distinct equal body
   # unmatched ruled call expects option tag on first but receives a natural or tuple.
   root=b.bind(lambda:b.tuple([b.local('d.p'),b.local('d.p')]),lambda a:b.add(['call','f',[b.local(a),b.local('d.p'),b.local(a)]]))
   b.d['program']['definitions']['f']={'parameters':['x','y','z'],'rules':[{'patterns':[['con','a',0,[]],['var','y'],['var','z']],'body':'v'}],'sites':{'v':['local','f.r0.y']}}
  elif i<43:root=b.chain('d.p',i-30,2)
  elif i<48:
   root=b.chain('d.p',3,2);b.d['grant']['W']=i-43
  elif i<51:
   root=b.chain('d.p',2,2);b.d['grant'].pop('C')
  elif i<54:root=b.case(b.tuple([]))
  elif i<56:
   # valid/invalid admission by visit count: test source boundary separately (model has different limit).
   root=b.local('d.p')
  elif i<58:
   # exact depth64 /65 reader limit tested via malformed irrelevant extra member.
   root=b.local('d.p');value=0
   for _ in range(63+(i-56)):value=[value]
   b.d['extra']=value
  else:root=b.chain('d.p',20 if i==58 else 24,2)
  d=b.finish(root)
  yield d
def serialize(d):return json.dumps(d,separators=(',',':'),ensure_ascii=False).encode('utf8')
def run_one(d,ob):
 raw=serialize(d);rc,new=M.evaluate(raw,ob);nb=M.wire(new);nr=0;est=0
 out=dict(start=d['start'],observer=ob,input_sha256=sha(raw),new_sha256=sha(nb),new_bytes=len(nb),new_rc=rc)
 legacy=None
 if rc==0 and new[-1]['kind']=='public-projection':
  nr,est=M.legacy_estimate(new[-1]);out.update(old_accesses=nr,new_accesses=len(new[-1]['private_projection_accesses']),legacy_upper=est,terminal_kind=next(k for k in ('result','failure','stop') if k in new[-1]['projection']),new_terminal_bytes=len(B.line(new[-1]).encode()))
  if est>M.CAP:out['status']='LEGACY_CAP_NOT_RUN';return out,nb,legacy
  rec=M.wire(new[:-1]+[M.to_legacy(new[-1])])
 else:rec=nb
 br,legacy=B.evaluate(raw,ob)
 out.update(old_rc=br,old_sha256=sha(legacy),old_bytes=len(legacy),reconstructed_sha256=sha(rec),status='MATCH' if (br,legacy)==(rc,rec) else 'DIFFERENCE')
 if legacy:
  out['old_terminal_bytes']=len(legacy.splitlines(keepends=True)[-1])
 return out,nb,legacy
def archive(entries,path):
 raw=json.dumps(entries,separators=(',',':'),ensure_ascii=False).encode()
 z=gzip.compress(raw,mtime=0);enc=base64.b64encode(z).decode();parts=[]
 for i in range(0,len(enc),120000):
  f=path.parent/(path.stem+f'-{i//120000:03}.gz.b64');v=(enc[i:i+120000]+'\n').encode();f.write_bytes(v);parts.append(dict(path=f.name,sha256=sha(v),bytes=len(v)))
 path.write_text(json.dumps(dict(raw_sha256=sha(raw),raw_bytes=len(raw),gzip_sha256=sha(z),parts=parts,entries=len(entries)),indent=2)+'\n')
if __name__=='__main__':
 start=time.monotonic();counts=collections.Counter();entries=[];differences=[]
 # Mandatory curated first, then seed panel, both observers.
 with (D/'TRIALS.jsonl').open('w') as log:
  for group,docs in [('fixed',curated()),('drawn',randoms())]:
   for d in docs:
    if time.monotonic()-start>160:break
    for ob in ('ordinary','linked-exact'):
     try:r,nb,old=run_one(d,ob)
     except Exception as e:r=dict(start=d['start'],observer=ob,status='HARNESS_ERROR',error=type(e).__name__+': '+str(e));nb=b'';old=None
     r['group']=group;counts[group,r['status']]+=1
     log.write(json.dumps(r,sort_keys=True)+'\n');log.flush()
     if group=='fixed':
      entries.append(dict(start=d['start'],observer=ob,document=d,record=base64.b64encode(nb).decode(),old_sha256=r.get('old_sha256'),status=r['status']))
     if r['status'] in ('DIFFERENCE','HARNESS_ERROR') and len(differences)<20:difference=dict(row=r,document=d,new=base64.b64encode(nb).decode(),old=base64.b64encode(old or b'').decode());differences.append(difference)
 archive(entries,D/'EXPECTED-ARCHIVE.json');archive(differences,D/'DIFFERENCE-ARCHIVE.json')
 print('counts',repr(counts),'elapsed',time.monotonic()-start,'RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
