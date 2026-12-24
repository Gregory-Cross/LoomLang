"""Frozen deterministic new rules documents, 1000, all cover via fallback."""
import random
def draw(i):
 r=random.Random(571000+i);n=r.randrange(2,10000);z=r.randrange(10001,30000);k=i%10
 # constant pool values unique, including empty tuple and nested admitted cases
 p={'x':n,'y':z,'zero':0,'one':1,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'inner':['case','option',2,1,'x'],'nested':['case','option',2,1,'inner'],'nonempty':['case','option',2,0,'x']}
 inp=['x','inner','nested','none','nonempty'][i%5]
 dsites={'a':['local','d.p'],'b':['literal','y'],'call':['call','g',['a','b']]};defs={}
 v=lambda s:['var',s];con=lambda tag,p:['con','option',tag,p];rule=lambda ps,body:{'patterns':ps,'body':body}
 if k==5: # one fresh activation per peeled payload, ordinary first and self tail thereafter
  g={'v':['local','g.r0.v'],'y':['local','g.r0.y'],'again':['call','g',['v','y']],'out':['local','g.r1.y']}
  rules=[rule([con(1,[v('v')]),v('y')],'again'),rule([v('x'),v('y')],'out')]
 elif k==6: # constructed tagged argument from root
  dsites['wrap']=['case','option',1,'a'];dsites['call']=['call','g',['wrap','b']]
  g={'u':['local','g.r0.u'],'y':['local','g.r0.y'],'sum':['prim','add',['u','y']],'fallback':['local','g.r1.y']}
  rules=[rule([con(1,[v('u')]),v('y')],'sum'),rule([v('x'),v('y')],'fallback')]
 elif k==7: # first pattern var binds, second fails kind; fallback full
  g={'s':['local','g.r0.x'],'out':['local','g.r1.y']}
  rules=[rule([v('x'),con(1,[v('y')])],'s'),rule([v('x'),v('y')],'out')]
 else:
  # nested con, empty payload con, tag mismatch, wrong-kind or matched, two-argument fallback
  g={'n':['local','g.r0.v'],'a':['local','g.r0.y'],'sum':['prim','add',['n','a']],'z':['literal','zero'],'u':['local','g.r2.v'],'b':['local','g.r2.y'],'pair':['tuple',['u','b']],'x':['local','g.r3.x'],'y':['local','g.r3.y'],'res':['tuple',['x','y']]}
  rules=[rule([con(1,[con(1,[v('v')])]),v('y')],'sum'),rule([con(0,[]),v('y')],'z'),rule([con(1,[v('v')]),v('y')],'pair'),rule([v('x'),v('y')],'res')]
  if k==8: # local within rule, let and additional tuple to exercise projection
   g['after']=['local','g.bind'];g['bind']=['let','res','after'];rules[-1]['body']='bind'
  if k==9: # nested analysis on variable, branch binder disjoint
   g['subject']=['local','g.r3.x'];g['outer']=['case_of','subject','option',[[0,'res'],[1,'branch']],None];g['branch']=['local','g.outer.b1'];rules[-1]['body']='outer'
 dsites['answer']=['tuple',['call']];root='answer'
 defs['d']=dict(parameters=['p'],root=root,sites=dsites);defs['g']=dict(parameters=['p','q'],rules=rules,sites=g)
 d=dict(batch='rules-fresh',start=str(i),context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool=p,admissions={'h':inp},offered=['h'],grant={'W':200000,'C':2000},declarations=[],selection=['d','call',1],builtin_pool=['empty','none'],program=dict(entry='d',definitions=defs))
 if i%13==0:d['grant']['W']=3 # refuse call after entry/local/literal (except constructed)
 elif i%13==1:d['grant']['C']=0
 elif i%13==2:d['context']['schedule']=dict(selection=['d','call',1],after=['before-quote','hold','commit'][i//13%3],cause='planned stop')
 return d
