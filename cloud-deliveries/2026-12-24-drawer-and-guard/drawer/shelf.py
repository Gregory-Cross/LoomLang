"""09, 11 and 13 with the eq, le and lt of the drawer behind their own."""
from common import *
print('program input: sites work construction | with the drawer behind its own eq, le, lt: sites work construction')
for nm in ('09','11','13'):
  for i in (1,2):
    d=load(nm,i,'a4-pair'); a=summary(run(d)); e=d; D=e['program']['definitions']; size=lambda d:sum(len(x['sites']) for x in d['program']['definitions'].values())
    s0=size(d)
    for k in ('eq','le','lt'):
        if k not in D: continue
        e,n=drawer.install(e,k)
        inn=lambda v:drawer.intern(e['pool'],v); E0=('tuple',); T=lambda j:inn(('case','truth',2,j,E0))
        e['program']['definitions'][k]={'parameters':['a','b'],'root':'r','sites':{'r':['case_of','c','option',[[1,'t']],'z'],'c':['call',n,['p','q']],'p':['local',k+'.a'],'q':['local',k+'.b'],
          'z':['literal',inn(('case','option',2,0,E0))],'t':['case_of','m','order',[[1,'y']],'w'],'m':['prim','compare',['v','one']],'v':['local',k+'.r.b0'],'one':['literal',inn(1)],'y':['literal',T(1)],'w':['literal',T(0)]}}
    e['grant']={'W':10**9,'C':10**9}; d['grant']=dict(e['grant']); a=summary(run(d)); b=summary(run(e))
    print(nm,i,s0,a[2:5],'|',size(e),b[2:5], f"{100*(b[3]/a[3]-1):+.0f}% work")
