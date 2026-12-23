import sys,pathlib,json,copy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));import gallery
failed=False
import builtins
def print(line,**kwargs):
 global failed
 try: failed=failed or json.loads(line).get('match') is False
 except (ValueError,TypeError,AttributeError):pass
 builtins.print(line,**kwargs)
p=pathlib.Path(sys.argv[1]);ev=pathlib.Path(sys.argv[2]);lock=pathlib.Path(sys.argv[3]);runs=p/'work/runs';out=p/'work/controls';out.mkdir(exist_ok=True)
keys=[('prime','01-prime'),('shortest','02-distance'),('pell','03-pell'),('matrix','04-smith'),('planarity','05-planar'),('polynomial','06-eisenstein'),('code','07-code'),('groups','08-group')]
for n,k in keys:
 d=gallery.load((p/'delivery/examples'/f'{k}.json').read_bytes())
 for kind,v,expect,w in [('cut',d,'UNKNOWN',0),('no-evidence',dict(d,evidence=None),'NOT_SHOWN',1000000),('wrong-question',dict(d,question=5),'NOT_A_QUESTION',1000000),('wrong-evidence',dict(d,evidence=5),'NOT_SHOWN',1000000)]:
  z=gallery.run(n,v,ev,lock,w=w,record=out/f'{k}-{kind}.jsonl',start=out/f'{k}-{kind}.start.json')
  print(json.dumps(dict(kind=kind,key=k,expect=expect,match=z['status']==expect,**z)),flush=True)
# exact original records, mutated *copies*; never passed to live wrapper.
def load(k):return gallery.load((runs/(k+'.start.json')).read_bytes()),(runs/(k+'.jsonl')).read_bytes()
def decoded(raw):return list(map(json.loads,raw.splitlines()))
def pack(r):return b'\n'.join(gallery.raw(x) for x in r)+b'\n'
d,b=load('01-prime');d2,b2=load('01-prime-false');r=decoded(b)
variants=[]
def reg(key,doc,s,expected='prime.0(⟨⟩)',shown=False):variants.append((key,doc,s,expected,shown))
reg('healthy-record',d,b,shown=True)
reg('missing projection',d,pack(r[:-1]));reg('no LF',d,b[:-1]);reg('wrong full binding',d2,b)
q=copy.deepcopy(r);q[-1]['start']='wrong';reg('changed start',d,pack(q))
q=copy.deepcopy(r);q[0]['start_context']['program']='wrong';reg('changed context',d,pack(q))
q=copy.deepcopy(r);q[-1]['projection']['stop']={'axis':'work'};reg('stop plus result',d,pack(q))
q=copy.deepcopy(r);q[0]['committed_prefix_after']=0;reg('prefix changed',d,pack(q))
q=copy.deepcopy(r);q[0]['event_debit']=[0,0];reg('changed debit',d,pack(q))
q=decoded(b2);q[-1]['projection']['result']='prime.0(⟨⟩)';reg('false projection text made positive',d2,pack(q))
q=decoded(b2);q[-1]['projection']['result']='prime.0(⟨⟩)';q[-1]['private_projection_accesses'][0]['reference']='prime';reg('false projection text and first reference changed',d2,pack(q))
reg('duplicate member',d,b.replace(b'"kind":',b'"kind":"private-event","kind":',1))
reg('wrong expected tag',d,b,'composite.0(⟨⟩)')
for k,doc,s,ex,shown in variants:
 try:st,*_=gallery.validate_record(s,doc,ex)
 except (ValueError,TypeError,KeyError,IndexError,RecursionError) as e:st='REFUSED_RECORD';msg=str(e)
 else:msg=''
 print(json.dumps(dict(kind='copied-record',key=k,status=st,expect_shown=shown,match=(st=='SHOWN')==shown,message=msg)),flush=True)

sys.exit(1 if failed else 0)
