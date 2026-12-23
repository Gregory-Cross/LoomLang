import json,base64,gzip,io,tarfile,pathlib,copy,sys,hashlib
from notation import *
P=pathlib.Path(__file__).parent; Q=P.parent
A=next((Q/'inputs/dot-deliveries').glob('*0374*'))
sys.path.insert(0,str(A));import importlib.util
spec=importlib.util.spec_from_file_location('original',A/'notation.py');orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
def df(p,r,s):return {'parameters':p,'root':r,'sites':s}
def graph(e,defs):return {'entry':e,'definitions':defs}
p1=graph('main',{'main':df(['x'],'sum',{'a':['local','main.x'],'b':['literal','one'],'sum':['prim','add',['a','b']]})})
p2=graph('main',{'main':df(['x'],'decision',{'a':['local','main.x'],'b':['literal','one'],'cmp':['prim','compare',['a','b']],'decision':['case_of','cmp','order',[[0,'lo'],[1,'eq'],[2,'hi']],None],'lo':['literal','one'],'eq':['local','main.x'],'hi':['local','main.x']})})
p3=graph('down',{'down':df(['x'],'decision',{'a':['local','down.x'],'z':['literal','zero'],'c':['prim','compare',['a','z']],'decision':['case_of','c','order',[[0,'lo'],[1,'eq'],[2,'loop']],None],'lo':['literal','zero'],'eq':['literal','zero'],'ar':['local','down.x'],'one0':['literal','one'],'dec':['prim','sub',['ar','one0']],'loop':['call','down',['dec']]})})
p4=graph('main',{'main':df(['x'],'hold',{'hold':['let','pair','pick'],'pair':['tuple',['a','b']],'a':['local','main.x'],'b':['literal','one'],'pick':['get','t','i'],'t':['local','main.hold'],'i':['literal','one']})})
p4bad=copy.deepcopy(p4);p4bad['definitions']['main']['sites']['i']=['literal','zero']
m=json.load(open(A/'CORPUS-ARCHIVE.json'));z=base64.b64decode(''.join((A/x['path']).read_text().strip() for x in m['parts']))
assert sha(z)==m['compressed_sha256'];b=gzip.decompress(z);assert sha(b)==m['tar_sha256']
with tarfile.open(fileobj=io.BytesIO(b)) as tf:
 for q in m['members']:
  rb=tf.extractfile(q['path']).read();assert len(rb)==q['bytes'] and sha(rb)==q['sha256']
  if q['path']=='starts/prime-true.start.json': prime=json.loads(rb)
p5=prime['program']
def wrap(p,label,x,pool,W=100,C=20):
 if x not in pool.values():pool=dict(pool,inputValue=x);inp='inputValue'
 else:inp=next(k for k,v in pool.items() if v==x)
 return {'batch':'N0379','start':label,'context':{'admission':'A0','admission_map':'M0','build':'Linux-Dot','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':label,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':inp},'offered':['input'],'grant':{'W':W,'C':C},'declarations':[],'program':p,'selection':[p['entry'],'entry',1],'builtin_pool':[]}
cases={'P1':wrap(p1,'P1',2,{'one':1}),'P2':wrap(p2,'P2',2,{'one':1}),'P3':wrap(p3,'P3',1,{'zero':0,'one':1}),'P4':wrap(p4,'P4',4,{'zero':0,'one':1}),'P4-planted':wrap(p4bad,'P4-planted',4,{'zero':0,'one':1}),'P5':prime}
cases['P5']['start']='P5'
D=P/'programs';D.mkdir(exist_ok=True)
for k,v in cases.items():
 (D/(k+'.start.json')).write_bytes(canon(v))
 g=v['program']
 for typ,emit,parse,suffix in [('explicit',orig.inverse,lambda s:orig.parse(s,graph_only=True)[0],'.loom'),('nested',emit_nested,parse_nested,'.nested'),('compact',emit_compact,parse_compact,'.compact')]:
  t=emit(g); assert canon(parse(t))==canon(g),(k,typ);(D/(k+suffix)).write_text(t)
 print(k,sha(canon(g)),sum(len(d['sites']) for d in g['definitions'].values()))
