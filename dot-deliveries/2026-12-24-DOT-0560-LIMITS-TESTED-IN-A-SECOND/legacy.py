import panel,sys,json,copy,hashlib
q=panel.q
def cases(ed):
 # Old B8 route: root not checked until after its children. Wide tuple
 # deliberately leaves root active. The 24th completed child is admitted;
 # attempting next distinct child meets guard.
 t=json.loads((q/ed/'reference/ocaml/b8-program-starts.json').read_text())[0]
 for n in (23,24,25):
  d=copy.deepcopy(t);d['start']=f'legacy-occurrence-{n}';d['fixture_key']=d['batch']+'/'+d['start']+'@d991d7712ccf';d['grant']={'W':1000,'C':1000};d['program']={'entry':'d0','definitions':{'d0':{'parameters':['p0'],'root':'n0','sites':{'n0':['tuple',[f'v{i}' for i in range(n)]],**{f'v{i}':['local','d0.p0'] for i in range(n)}}}}}
  yield d['start'],panel.raw(d),0 if n<=24 else 2,'legacy-occurrence'
 # Legacy form walk counts distinct returned call contexts, unlike E3. Plain
 # unary chain reaching tuple formation, all pool/definition starts explicit.
 for n in (7,8,9):
  d=copy.deepcopy(t);d['start']=f'legacy-forms-{n}';d['fixture_key']=d['batch']+'/'+d['start']+'@d991d7712ccf';d['grant']={'W':1000,'C':1000};ds={}
  for i in range(n):
   ds[f'd{i}']={'parameters':['p0'],'root':'n0','sites':{'n0':['call',f'd{i+1}',['n1']] if i+1<n else ['tuple',['n1']],'n1':['local',f'd{i}.p0']}}
  d['program']={'entry':'d0','definitions':ds}
  yield d['start'],panel.raw(d),0 if n<=8 else 2,'legacy-forms'
 # Alternative B8 ground walk has shared steps rather than E3 iterative path.
 for n in (23,24,25):
  d=copy.deepcopy(t);d['start']=f'legacy-root-{n}';d['fixture_key']=d['batch']+'/'+d['start']+'@d991d7712ccf'
  d['pool']={'v0':['natural',1,'0'],'v1':['natural',1,'1'],'u0':['tuple',[]],'u1':['case','option',2,0,'u0'],'x':['tuple',['v1']*(n-1)]};d['builtin_pool']=[];d['admissions']={'h0':'x'}
  d['program']={'entry':'d0','definitions':{'d0':{'parameters':['p0'],'root':'n0','sites':{'n0':['local','d0.p0']}}}}
  yield d['start'],panel.raw(d),0 if n<=24 else 2,'legacy-root'
if __name__=='__main__':
 ed=sys.argv[1]
 for n,b,w,g in cases(ed):print(json.dumps(panel.report(n,b,w,g,q/('twin-'+ed)/'evaluator',q/('official-'+ed))),flush=True)
