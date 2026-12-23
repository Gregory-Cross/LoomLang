"""Known E3 admission and ruled-jump controls, benign old evaluator observation."""
import copy,json,pathlib,sys,resource,hashlib
from hand_source import Build,C,EMPTY
from mutants import start
from new_panel import raw
from reader_bridge import check
from native_capture import capture,inside
from panel_run import make
from proposer import build_a,build_b
import checker_a,checker_b
def cases():
 d=start('local.read',2)
 z=copy.deepcopy(d);z['program']['definitions']['main']['parameters']=['entry']
 for x in z['program']['definitions']['main']['sites'].values():
  if x[0]=='local':x[1]='main.entry'
 yield 'reserved-param-renamed',z,raw(z)
 z=copy.deepcopy(d);z['grant'].pop('C');yield 'missing-grant',z,raw(z)
 z=copy.deepcopy(d);z['pool']['dup']=2;yield 'duplicate-pool-content',z,raw(z)
 z=copy.deepcopy(d);z['pool']['wrongwidth']=['natural',4,'1'];yield 'invalid-width',z,raw(z)
 z=copy.deepcopy(d);z['program']['definitions']['main']['sites']['unconnected']=['literal',next(iter(z['pool']))];yield 'disconnected',z,raw(z)
 z=copy.deepcopy(d);z['selection']=['main','unknown',0];yield 'ordinary-selection-ignore',z,raw(z)
 z=copy.deepcopy(d);z['declarations'].append(['zeroChoice',0]);yield 'zero-count',z,raw(z)
 z=copy.deepcopy(d);b=raw(z).decode().encode('utf-16');yield 'UTF16',z,b
 z=copy.deepcopy(d);z['batch']='DOT0362-escaped-a';b=raw(z).replace(b'escaped-a',b'escaped-\\u0061');yield 'escape-lexical',z,b
 # B14 direct analysis used as operand, complete coverage.
 q=Build();x=q.lit('main',C(0,EMPTY));left=q.lit('main',2);right=q.lit('main',3);an=q.s('main',['case_of',x,'c',[[0,left],[1,right]],None]);y=q.lit('main',1);q.root('main',q.s('main',['prim','add',[an,y]]));z=q.doc('b14-direct',1);z['declarations']=[['c',2]];yield 'B14-direct',z,raw(z)
 q=Build();x=q.lit('main',C(0,EMPTY));left=q.lit('main',2);q.root('main',q.s('main',['case_of',x,'c',[[0,left]],None]));z=q.doc('missing-branch',1);z['declarations']=[['c',2]];yield 'missing-branch',z,raw(z)
 # Independent proof reader's one-rule then variable head tail-jump example.
 for kind,exp in [('jump-return',[6,0,6]),('jump-unmatched',[5,0,5]),('jump-hold',[4,0,4]),('jump-commit',[5,0,5])]:
  q=Build();q.add('f',['p']);r=q.s('f',['call','f',[q.lit('f',EMPTY)]]);rows=[([['con','c',0,[]]],r)]
  if kind!='jump-unmatched':rows.append(([['var','u']],q.loc('f','f.r1.u')))
  q.rules('f',rows);q.root('main',q.s('main',['call','f',[q.loc('main','main.p')]]));z=q.doc(kind,C(0,EMPTY));z['declarations']=[['c',2]]
  if kind in ('jump-hold','jump-commit'):z['context']['schedule']={'selection':['f',r,1],'after':kind.split('-')[1],'cause':'proof-reader-control'}
  yield kind,z,raw(z)
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));exe=pathlib.Path(sys.argv[1]).resolve();assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 for name,d,b in cases():
  n=capture(exe,b,d);a,p=make(build_a,b);c,q=make(build_b,b)
  print(json.dumps({'name':name,'native':n,'a':checker_a.verify(b,a) if a else p,'b':checker_b.verify(b,c) if c else q,'a_inside':inside(a['bounds'],n) if a else None,'b_inside':inside(c['bounds'],n) if c else None,'independent':check(b)},ensure_ascii=False))
