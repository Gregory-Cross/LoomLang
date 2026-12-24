import panel,sys,json,copy
q=panel.q
def cases(ed):
 t=json.loads((q/ed/'reference/ocaml/b4-program-starts.json').read_text())[0]
 for n in (7,8,9):
  d=copy.deepcopy(t);d['start']=f'B4-forms-{n}';d['grant']={'W':1000,'C':1000};ds={}
  for i in range(n):
   ds[f'd{i}']={'parameters':['p0'],'root':'n0','sites':{'n0':['call',f'd{i+1}',['n1']] if i+1<n else ['tuple',['n1']],'n1':['local',f'd{i}.p0']}}
  d['program']={'entry':'d0','definitions':ds}
  yield d['start'],panel.raw(d),0 if n<=8 else 2,'B4-forms'
 t=json.loads((q/ed/'reference/ocaml/b8-program-starts.json').read_text())[0]
 for n in (23,24,25):
  d=copy.deepcopy(t);d['start']=f'B8-roots-{n}';d['fixture_key']=d['batch']+'/'+d['start']+'@d991d7712ccf'
  # reserved roots u0 + u1 visit three entries, including u0 twice
  d['pool']={'v0':['natural',1,'0'],'v1':['natural',1,'1'],'u0':['tuple',[]],'u1':['case','option',2,0,'u0'],'x':['tuple',['v1']*(n-1)]};d['builtin_pool']=['u0','u1'];d['admissions']={'h0':'x'}
  d['program']={'entry':'d0','definitions':{'d0':{'parameters':['p0'],'root':'n0','sites':{'n0':['local','d0.p0']}}}}
  yield d['start'],panel.raw(d),0 if n<=24 else 2,'B8-roots'
 t=next(x for x in json.loads((q/ed/'reference/ocaml/b13-program-starts.json').read_text()) if x['start']=='G22' and x['reading']=='B')
 for n in (7,8,9):
  d=copy.deepcopy(t);d['start']=f'B13-completion-{n}';d['fixture_key']=d['batch']+'/'+d['start']+'@c73d41295dfc'
  k=2 if n<=8 else 3
  d['reading']='A';d['pool']={'v0':k};d['admissions']={'h0':'v0'};d['grant']={'W':1000,'C':1000}
  sites={'n0':['for','n1','n2','n3'],'n1':['local','d0.p0'],'n2':['local','d0.p0'],'n3':['local','d0.n0.y']}
  root='n0'
  if n==8:sites.update({'nn':['let','extra','n0'],'extra':['local','d0.p0']});root='nn'
  d['program']={'entry':'d0','definitions':{'d0':{'parameters':['p0'],'root':root,'sites':sites}}};d['selection']=['d0','n0.turn',1]
  yield d['start'],panel.raw(d),0,'B13-completion'
if __name__=='__main__':
 ed=sys.argv[1]
 for n,b,w,g in cases(ed):
  if g=='B13-completion':
   rc,out,err,secs=panel.capture(q/('twin-'+ed)/'evaluator',b);o,ob,oe,_=panel.capture(q/('official-'+ed),b)
   z={'case':n,'group':g,'exit':rc,'official_exit':o,'expected_capped':n.endswith('-9'),'capped':b'"CAPPED"' in out,'official_capped':b'"CAPPED"' in ob,'diagnostic':err[:300],'sha256':panel.hashlib.sha256(b).hexdigest(),'stdout_sha256':panel.hashlib.sha256(out).hexdigest(),'bytes':len(out),'seconds':secs}
  else:z=panel.report(n,b,w,g,q/('twin-'+ed)/'evaluator',q/('official-'+ed))
  print(json.dumps(z),flush=True)
