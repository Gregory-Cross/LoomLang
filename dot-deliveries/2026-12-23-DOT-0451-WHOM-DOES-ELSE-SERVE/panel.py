"""Card 0451 frozen finite typed/whole-else comparisons (Python page model only)."""
import pathlib,json,hashlib,copy,sys,resource,collections
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
root=pathlib.Path(__file__).resolve().parent
q=root.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(o):return (json.dumps(o,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
manifest=json.loads((q/'public-inputs.json').read_text())
for p in manifest['files']:
 b=(q/'inputs'/p['path']).read_bytes()
 assert len(b)==p['bytes'] and sha(b)==p['sha256'],p['path']
prior=next((q/'inputs/dot-deliveries').glob('*0406*'))/'corrected.py'
sys.path.insert(0,str(prior.parent))
import corrected as typed
# patch only one clause: keep all prior admission and execution elsewhere.
old="   else:b=None;binding=None;sel=dict(kind='Q-CaseNone',reference=self.none.r)"
new="""   else:
    b=x[4];binding=None
    sel=dict(kind='else',body=site(d,b)) if b is not None else dict(kind='Q-CaseNone',reference=self.none.r)"""
src=prior.read_text();assert src.count(old)==1
assert (root/'universal.py').read_text()==src.replace(old,new)
sys.path.insert(0,str(root))
import universal
pool={'empty':['tuple',[]],'z':0,'three':3,'seven':7,'eight':8,
      'yes':['case','truth',2,1,'empty'],'no':['case','truth',2,0,'empty'],
      'c0v':['case','cert',2,0,'seven'],'c0lo':['case','cert',2,0,'three'],
      'c0hi':['case','cert',2,0,'eight'],'c0bad':['case','cert',2,0,'empty'],
      'c1':['case','cert',2,1,'seven'],
      'child0':['case','child',2,0,'seven'],'child1':['case','child',2,1,'seven'],
      'treeok':['case','tree',2,0,'child0'],'treeinner1':['case','tree',2,0,'child1'],
      'treebad':['case','tree',2,0,'three'],'treeother':['case','tree',2,0,'c1'],
      'tree1':['case','tree',2,1,'child0'],'tup':['tuple',['three','seven']]}
def plain(sites,root='a'):return {'parameters':['p'],'sites':sites,'root':root}
def rules(sites,r):return {'parameters':['p'],'sites':sites,'rules':r}
def arm(c,j,v):return ['con',c,j,[['var',v]]]
def row(p,b):return {'patterns':[p],'body':b}
def local(n):return ['local',n]
def literal(n):return ['literal',n]
cert={'d':plain({'a':['case_of','s','cert',[[0,'b']],'f'],'s':local('d.p'),
 'b':['case_of','cmp','order',[[1,'y']],'n'],'cmp':['prim','compare',['arg','k']],
 'arg':local('d.a.b0'),'k':literal('seven'),'y':literal('yes'),'n':literal('no'),'f':literal('no')})}
cert_rules={'d':plain({'a':['call','check',['s']],'s':local('d.p')}),
 'check':rules({'b':['call','decide',['cmp']],'cmp':['prim','compare',['arg','k']],
  'arg':local('check.r0.v'),'k':literal('seven'),'f':literal('no')},[row(arm('cert',0,'v'),'b'),row(['var','other'],'f')]),
 'decide':rules({'yes':literal('yes'),'no':literal('no')},[row(['con','order',1,[]],'yes'),row(['var','other'],'no')])}
read={'d':plain({'a':['case_of','s','tree',[[0,'b']],'f'],'s':local('d.p'),
 'b':['case_of','t','child',[[0,'v']],'n'],'t':local('d.a.b0'),
 'v':local('d.b.b0'),'n':literal('z'),'f':literal('z')})}
read_rules={'d':plain({'a':['call','readtree',['s']],'s':local('d.p')}),
 'readtree':rules({'b':['call','readchild',['arg']],'arg':local('readtree.r0.v'),'f':literal('z')},[row(arm('tree',0,'v'),'b'),row(['var','other'],'f')]),
 'readchild':rules({'v':local('readchild.r0.v'),'f':literal('z')},[row(arm('child',0,'v'),'v'),row(['var','other'],'f')])}
min_typed={'d':plain({'a':['case_of','s','cert',[[0,'f']],'n'],'s':local('d.p'),'f':literal('yes'),'n':literal('no')})}
min_univ={'d':plain({'a':['case_of','s','cert',[[0,'n']],'y'],'s':local('d.p'),'n':literal('no'),'y':literal('yes')})}
no_else={'d':plain({'a':['case_of','s','cert',[[0,'x'],[1,'y']],None],'s':local('d.p'),'x':literal('yes'),'y':literal('no')})}
zero_else={'d':plain({'a':['case_of','s','zerochoice',[],None],'s':local('d.p')})}
programs={'certificate':cert,'certificate-total-rules':cert_rules,'reader':read,'reader-total-rules':read_rules,
          'typed-mistake':min_typed,'universal-mistake':min_univ,'no-else':no_else,'zero-choice':zero_else}
inputs={'certificate':['c0v','c0lo','c0hi','c0bad','c1','three','empty','treeok','tup'],
        'certificate-total-rules':['c0v','c0lo','c0hi','c0bad','c1','three','empty','treeok','tup'],
        'reader':['treeok','treeinner1','treebad','treeother','tree1','three','empty','c1','tup'],
        'reader-total-rules':['treeok','treeinner1','treebad','treeother','tree1','three','empty','c1','tup'],
        'typed-mistake':['three','c0v','c1'],'universal-mistake':['three','c0v','c1'],
        'no-else':['three','c0v','c1'],'zero-choice':['three','c0v','c1']}
# All case labels are explicitly declared; use existing E3 record profile for both
# because the universal row is an experimental hypothetical, not an admitted E3 edition.
def doc(name,k,W,C):
 return {'batch':'Else451','start':f'{name}-{k}-W{W}-C{C}','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':k},'offered':['h'],'grant':{'W':W,'C':C},'declarations':[['cert',2],['tree',2],['child',2],['zerochoice',0]],'program':{'entry':'d','definitions':programs[name]},'selection':['d','s',1],'builtin_pool':['empty','yes','no']}
T='truth.1(⟨⟩)';F='truth.0(⟨⟩)';N='option.0(⟨⟩)'
# independent expected ordered charges on full path, including destination site.
# Tags below are fixed in fixture data: this is intentionally not evaluator reuse.
def path(name,k,whole):
 L=[('d','entry',1,0),('d','s',1,0)]
 def pay(d,o,w=1,c=0):L.append((d,o,w,c))
 if name in ('certificate','certificate-total-rules'):
  total=name.endswith('rules');d='check' if total else 'd'
  if total:pay('d','a')
  if k.startswith('c0'):
   pay(d,'arg');pay(d,'k')
   if k=='c0bad':w=1+3+1;c=0
   else:
    a={'c0v':3,'c0lo':2,'c0hi':4}[k];b=3;p=(2*(a+b+2)).bit_length()
    w=a+b+3+4*p+1+(2*max(a,b) if a==b else 0);c=2
   pay(d,'cmp',w,c)
   if total:pay('check','b');pay('decide','yes' if k=='c0v' else 'no')
   elif k!='c0bad' or whole:pay('d','y' if k=='c0v' else 'n')
   else:return L,N
   return L,T if k=='c0v' else F
  if k=='c1' or whole or total:pay(d,'f');return L,F
  return L,N
 if name in ('reader','reader-total-rules'):
  total=name.endswith('rules');d='readtree' if total else 'd'
  if total:pay('d','a')
  if k in ('treeok','treeinner1','treebad','treeother'):
   pay(d,'arg' if total else 't')
   if total:pay('readtree','b')
   if k=='treeok':pay('readchild' if total else 'd','v');return L,7
   if k=='treeinner1' or whole or total:pay('readchild' if total else 'd','f' if total else 'n');return L,0
   return L,N
  if k=='tree1' or whole or total:pay(d,'f');return L,0
  return L,N
 if name=='typed-mistake':
  if k=='c0v':pay('d','f');return L,T
  if k=='c1' or whole:pay('d','n');return L,F
  return L,N
 if name=='universal-mistake':
  if k=='c0v':pay('d','n');return L,F
  if k=='c1' or whole:pay('d','y');return L,T
  return L,N
 if name=='no-else':
  if k=='c0v':pay('d','x');return L,T
  if k=='c1':pay('d','y');return L,F
  return L,N
 assert name=='zero-choice';return L,N
def expect(name,k,whole,W,C):
 steps,result=path(name,k,whole);w=c=0;paid=[]
 for d,o,a,b in steps:
  axis='work' if W-w<a else 'construction' if C-c<b else None
  if axis:return {'result':None,'stop':axis,'stop_site':d+'.'+o,'paid':paid,'W':w,'C':c}
  w+=a;c+=b;paid.append([d+'.'+o,a,b])
 return {'result':result,'stop':None,'stop_site':None,'paid':paid,'W':w,'C':c}
def actual(engine,d,ob):
 rc,raw=engine.evaluate(canonical(d),ob)
 if rc:return {'exit':rc,'bytes':len(raw),'sha256':sha(raw)}
 rows=list(map(json.loads,raw.splitlines()));projection=rows[-1]['projection'];event=[l for l in rows if l['kind']=='private-event'];paid=[[l['site'],*l['event_debit']] for l in event if 'commit' in l['terminal']];last=event[-1];stop=last['terminal'].get('stop')
 return {'result':projection.get('result'),'stop':projection.get('stop',{}).get('axis'),'stop_site':stop.get('site') if stop else None,'paid':paid,'W':last['committed_pair'][0],'C':last['committed_pair'][1],'exit':0,'lines':len(rows),'bytes':len(raw),'sha256':sha(raw),'selections':[l['selection']['kind'] for l in rows if l.get('transition')=='analysis-select'],'sample':projection.get('selected_debit'),'available':projection.get('available')},raw
def main():
 out=[];cases=[];counts=collections.Counter()
 # rich full grants + all work cut grants up to larger complete price for 48 planned starts,
 # construction cut with full W; duplicate pairs removed.
 for name,ks in inputs.items():
  for k in ks:
   limits=[sum(s[2] for s in path(name,k,whole)[0]) for whole in (False,True)]
   maxw=max(limits)
   grants=[(500,20)]+[(w,20) for w in range(maxw+1)]+[(500,c) for c in (0,1,2)]
   for W,C in grants:
    d=doc(name,k,W,C)
    for observer in ('ordinary','linked-exact'):
     a=[]
     for whole,engine in ((False,typed),(True,universal)):
      e=expect(name,k,whole,W,C);o=actual(engine,d,observer)
      if isinstance(o,tuple):o,raw=o
      else:raw=b''
      equal=all(o.get(key)==v for key,v in e.items()) and o['exit']==0
      if observer=='linked-exact' and o['exit']==0:
       sel=[x for x in e['paid'] if x[0]=='d.s'];sample=([1,0],[W-2,C]) if sel else ([0,0],[W-e['W'],C-e['C']]);equal=equal and (o['sample'],o['available'])==sample
      counts['MATCH' if equal else 'MISMATCH']+=1
      row={'program':name,'input':k,'grant':[W,C],'observer':observer,'rule':'universal' if whole else 'typed','expected':e,'actual':o,'equal':equal}
      out.append(row);a.append((o,raw))
      if W==500 and C==20:
       namef=f'{name}-{k}-{observer}-{row["rule"]}.jsonl';(root/'records').mkdir(exist_ok=True);(root/'records'/namef).write_bytes(raw)
     different=a[0][0].get('sha256')!=a[1][0].get('sha256')
     counts['paired-different' if different else 'paired-same']+=1
    cases.append(d)
 (root/'RUNS.jsonl').write_bytes(b''.join(canonical(r)for r in out))
 # Full fixture for each program/input; all grants reproducible from generator.
 (root/'STARTS.jsonl').write_bytes(b''.join(canonical(d) for d in cases if d['grant']=={'W':500,'C':20}))
 print('counts',dict(counts),'paired starts',len(cases))
if __name__=='__main__':main()
