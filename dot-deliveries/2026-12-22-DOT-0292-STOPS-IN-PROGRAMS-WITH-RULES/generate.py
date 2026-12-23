"""Construct the frozen candidate documents. No execution of Loom."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
def v(x):return ['var',x]
def pat(k,child=None):return ['con','c',k,[] if child is None else [v(child)]]
def node(x):return ['local',x]
def lit(x):return ['literal',x]
def call(f,*a):return ['call',f,list(a)]
def case(k,s):return ['case','c',k,s]
def plain(p,s,root):return dict(parameters=p,sites=s,root=root)
def ruled(p,s,rs):return dict(parameters=p,sites=s,rules=[dict(patterns=a,body=b) for a,b in rs])
def accept(name='f'):
 return ruled(['p'],{'ok':node(name+'.r0.x')},[([v('x')],'ok')])
def reject(name='f'):
 return ruled(['p'],{'ok':node(name+'.r0.x')},[([pat(0,'x')],'ok')])
def loop(success=True):
 # c.0 carries strictly shorter nested value. c.1 or natural is base depending on family.
 sites={'rd':node('f.r0.x'),'again':call('f','rd')}
 rs=[([pat(0,'x')],'again')]
 if success:sites['end']=node('f.r1.y');rs.append(([v('y')],'end'))
 return ruled(['p'],sites,rs)
def doc(i,n,defs,inp,phase,target,grant):
 pool={'n':n,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'a':['case','c',2,0,'n'],'b':['case','c',2,1,'n'],'aa':['case','c',2,0,'a'],'seven':7}
 # avoid duplicate literal catalogue content if n==7 (n variants 1..4).
 return {'batch':'dot0292','start':i,'context':{'admission':'A0','admission_map':'M0','build':'H0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P0','schedule':{'selection':target,'after':phase,'cause':'paper-scheduled-stop'},'scope':'serial-root'},'pool':pool,'admissions':{'h':inp},'offered':['h'],'grant':{'W':grant[0],'C':grant[1]},'declarations':[['c',2]],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':['empty','none']}
def main(s,r='use'):return plain(['a'],s,r)
def single(f='f'):return main({'rd':node('main.a'),'use':call(f,'rd')})
def make(group,j,n,phase):
 d={'main':single(),'f':accept()};inp='n';t=['main','use',1];grant=(128,32)
 if group=='S':
  if j==2:
   inp='b';d['f']=ruled(['p'],{'fail':node('f.r0.x'),'ok':node('f.r1.y')},[([pat(0,'x')],'fail'),([v('y')],'ok')])
  elif j==3:
   d['main']=main({'left':lit('seven'),'rd':node('main.a'),'inner':call('f','rd'),'use':call('g','left','inner')})
   d['g']=ruled(['p','q'],{'ok':node('g.r0.y')},[([v('x'),v('y')],'ok')]);t=['main','inner',1]
  elif j==4:
   inp='a'
   d['main']=main({'rd':node('main.a'),'subj':call('f','rd'),'br0':node('main.use.b0'),'arm':call('g','br0'),'br1':lit('seven'),'use':['case_of','subj','c',[[0,'arm'],[1,'br1']],None]})
   d['g']=accept('g');t=['main','subj',1]
  elif j==5:t=['f','ok',1]
  elif j==6:
   d['f']=ruled(['p'],{'rd':node('f.r0.x'),'ok':call('g','rd')},[([v('x')],'ok')]);d['g']=accept('g');t=['f','ok',1]
  elif j in (7,8):
   d['f']=loop();inp='a' if j==7 else 'aa';t=['f','again',1 if j==7 else 2]
  elif j==9:
   d['main']=main({'r1':node('main.a'),'r2':node('main.a'),'c1':call('g','r1'),'c2':call('g','r2'),'use':['tuple',['c1','c2']]})
   d['g']=plain(['p'],{'rd':node('g.p'),'inner':call('f','rd')},'inner');t=['g','inner',2]
  elif j==10:
   d['f']=ruled(['p'],{'rd':node('f.r0.x'),'ok':case(1,'rd')},[([v('x')],'ok')]);t=['f','ok',1]
 elif group=='U':
  inp='b';d['f']=reject();phase='commit'
  if j==2:
   d['main']=main({'left':lit('seven'),'rd':node('main.a'),'inner':call('f','rd'),'use':call('g','left','inner')})
   d['g']=ruled(['p','q'],{'ok':node('g.r0.y')},[([v('x'),v('y')],'ok')]);t=['main','inner',1]
  elif j==3:
   d['main']=main({'rd':node('main.a'),'subj':call('f','rd'),'br0':node('main.use.b0'),'arm':call('g','br0'),'br1':lit('seven'),'use':['case_of','subj','c',[[0,'arm'],[1,'br1']],None]})
   d['g']=accept('g');t=['main','subj',1]
  elif j==4:
   d['f']=ruled(['p'],{'rd':node('f.r0.x'),'ok':call('g','rd')},[([v('x')],'ok')]);d['g']=reject('g');t=['f','ok',1]
  elif j==5:
   d['f']=loop(False);inp='a';t=['f','again',1]
 else:
  if j<=3:grant=(2,32);phase=['before-quote','hold','commit'][j-1]
  elif j==4:
   d['f']=ruled(['p'],{'rd':node('f.r0.x'),'ok':case(1,'rd')},[([v('x')],'ok')]);t=['f','ok',1];grant=(128,1);phase='hold'
  elif j==5:
   d['main']=main({'rd':node('main.a'),'formed':case(1,'rd'),'use':call('f','formed')});grant=(128,1);phase='commit'
 return d,inp,t,phase,grant
def build():
 docs=[];index=[]
 for group, nf, variants, phases in [('S',10,2,['before-quote','hold','commit']),('U',5,4,['commit']),('C',5,4,['hold'])]:
  k=0
  for j in range(1,nf+1):
   for n in range(1,variants+1):
    for ph in phases:
     k+=1;name=f'{group}{k:03}';d,inp,t,p,g=make(group,j,n,ph)
     docs.append(doc(name,n,d,inp,p,t,g));index.append(dict(id=name,group=group,family=j,variant=n,target=t,phase=p,grant=g))
 assert len(docs)==100
 return docs,index
if __name__=='__main__':
 docs,index=build()
 (P/'STARTS.jsonl').write_text(''.join(json.dumps(d,separators=(',',':'))+'\n' for d in docs))
 (P/'INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
