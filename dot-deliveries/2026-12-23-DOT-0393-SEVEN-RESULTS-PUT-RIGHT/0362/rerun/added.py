import pathlib,sys,json,copy,tempfile,subprocess,resource,time
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'price'))
from hand_source import Build,T,C,EMPTY
from new_panel import raw
from native_capture import capture,inside
from panel_run import make
from proposer import build_a,build_b
import proposer,checker_a,checker_b,kernel_a as A,kernel_b as B,dual,guard_io
from mutants import code_mutated,start
import admission_controls
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
exe=pathlib.Path(sys.argv[1]).resolve();assert guard_io.sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def gen(kind,i,g=None):
 b=Build();vs={'moving-get':T(9,7,8),'moving-compare':T(9,7,1,8),'partial-failure':T(9,7,C(0,EMPTY),C(1,EMPTY))}[kind]
 t=b.lit('main',vs);j=b.loc('main','main.p');k=b.s('main',['get',t,j])
 if kind=='moving-compare':k=b.s('main',['prim','compare',[k,b.lit('main',8)]])
 if kind=='partial-failure':
  b.add('f',['p']);b.rules('f',[([['con','c',0,[]]],b.lit('f',1))]);k=b.s('main',['call','f',[k]]);k=b.s('main',['tuple',[k,b.lit('main',7)]])
 b.root('main',k);d=b.doc(kind+'-'+str(i)+'-'+str(g),i)
 if g:d['grant']=dict(zip(('W','C'),g))
 return d
def out(q):print(json.dumps(q,ensure_ascii=True),flush=True)
for k in ('moving-get','moving-compare','partial-failure'):
 for i in (2,3):
  d=gen(k,i);r=raw(d);n=capture(exe,r,d);a=build_a(r);b=build_b(r)
  out(dict(kind=k,i=i,native=n,certA=a['bounds'],certB=b['bounds'],crossA=checker_a.verify(r,b),crossB=checker_b.verify(r,a),A=checker_a.verify(r,a),B=checker_b.verify(r,b),insideA=inside(a['bounds'],n),insideB=inside(b['bounds'],n),domainA=a['args'],domainB=b['args']))
for g in ((48,2),(47,2),(48,1)):
 d=gen('moving-compare',3,g);r=raw(d);n=capture(exe,r,d);a=build_a(r);b=build_b(r)
 out(dict(kind='grant',grant=g,native=n,certA=a['bounds'],certB=b['bounds'],insideA=inside(a['bounds'],n),insideB=inside(b['bounds'],n)))
# Wider valid table than exact offered domain: pass the wider root through a monkeypatched proposer function.
d=gen('moving-compare',3);r=raw(d)
for arm,ker,fn,attr,check in [('A',A,build_a,'start_args',checker_a),('B',B,build_b,'start_domain',checker_b)]:
 orig=getattr(ker,attr)
 v=((('n',0,7),),) if arm=='A' else (frozenset({('n',0,7)}),)
 setattr(ker,attr,lambda d:v)
 try:c=fn(r)
 finally:setattr(ker,attr,orig)
 out(dict(kind='domain-guard',arm=arm,args=c['args'],normal=check.verify(r,c),weakened=code_mutated(check,'skip-root').verify(r,c)))
# CLI tests use temporary separate paths; original CLI is the weakened guard control. No external code.
cases=[('valid',start('local.read',2),None)]
for name,d,r in admission_controls.cases():
 if name in ('disconnected','B14-direct','escape-lexical'):cases.append((name,d,r))
z=start('local.read',2);z['context']['schedule']={'selection':['main','notthere',1],'after':'commit','cause':'unknown-site'};cases.append(('unknown-schedule',z,None))
for name,d,r in cases:
 r=r or raw(d);n=capture(exe,r,d)
 with tempfile.TemporaryDirectory() as dr:
  q=pathlib.Path(dr);(q/'d').write_bytes(r)
  for cmd in ('safe_cli_original.py','safe_cli.py'):
   for arm in ('a','b'):
    cf=q/(cmd+arm);a=subprocess.run([sys.executable,'-B',str(P/'price'/cmd),'make-'+arm,str(q/'d'),str(cf)],capture_output=True,text=True,timeout=8)
    o=dict(kind='cli',name=name,command=cmd,arm=arm,returncode=a.returncode,stdout=a.stdout,stderr=a.stderr,cert_written=cf.exists(),native=n)
    if cf.exists():
     b=subprocess.run([sys.executable,'-B',str(P/'price'/cmd),'check-'+arm,str(q/'d'),str(cf)],capture_output=True,text=True,timeout=8);o['check']=[b.returncode,b.stdout,b.stderr]
    out(o)
