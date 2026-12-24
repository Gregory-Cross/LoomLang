"""1000 frozen paired E3/E4 starts; compiled program text reused only at exact bundle hash."""
import random
def draw(i,profile):
 rng=random.Random(575000+i);n=rng.randrange(2,9000);k=i%10;z=10001
 p={'x':n,'y':z,'zero':0,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'inner':['case','option',2,1,'x'],'nested':['case','option',2,1,'inner'],'nonempty':['case','option',2,0,'x']}
 inp=['x','inner','nested','none','nonempty'][k%5]
 v=lambda q:['var',q]
 con=lambda tag,children:['con','option',tag,children]
 rule=lambda ps,b:dict(patterns=ps,body=b)
 dsites={'a':['local','d.p'],'b':['literal','y'],'call':['call','g',['a','b']],'result':['tuple',['call']]}
 defs={'d':dict(parameters=['p'],root='result',sites=dsites)}
 if k in (5,6): # self-tail, can eventually be unmatched; cost of each call paid
  g={'u':['local','g.r0.u'],'w':['local','g.r0.w'],'again':['call','g',['u','w']],'out':['local','g.r1.w']}
  rules=[rule([con(1,[v('u')]),v('w')],'again'),rule([con(0,[]),v('w')],'out')]
  inp='nested' if k==5 else 'none'
 elif k in (7,8): # E4 can hand over another definition; h fails or matches
  g={'u':['local','g.r0.u'],'w':['local','g.r0.w'],'hand':['call','h',['u','w']]}
  rules=[rule([con(1,[v('u')]),v('w')],'hand')]
  h={'x':['local','h.r0.x'],'b':['local','h.r0.b'],'out':['tuple',['x','b']]}
  defs['h']=dict(parameters=['p','q'],sites=h,rules=[rule([con(1,[v('x')]),v('b')],'out')])
  inp='inner' if k==7 else 'nested'
 elif k==9: # two positions name same block, different acquired tickets; first binds then second fails
  dsites['b']=['local','d.p']
  g={'x':['local','g.r0.x'],'out':['tuple',['x']]}
  rules=[rule([v('x'),con(0,[])],'out')]
  inp='inner'
 else:
  g={'u':['local','g.r0.u'],'w':['local','g.r0.w'],'sum':['prim','add',['u','w']],'answer':['local','g.r1.w']}
  rules=[rule([con(1,[con(1,[v('u')])]),v('w')],'sum'),rule([con(0,[]),v('w')],'answer')]
 defs['g']=dict(parameters=['p','q'],rules=rules,sites=g)
 d=dict(batch='unmatched-fresh',start=str(i),context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile=profile),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool=p,admissions={'h':inp},offered=['h'],grant={'W':200000,'C':2000},declarations=[],selection=['d','call',1],builtin_pool=['empty','none'],program=dict(entry='d',definitions=defs))
 if i%17==0:d['grant']['W']=3
 elif i%17==1:d['context']['schedule']=dict(selection=['d','call',1],after=['before-quote','hold','commit'][i//17%3],cause='planned stop')
 elif i%17==2:d['grant']['C']=0
 return d
