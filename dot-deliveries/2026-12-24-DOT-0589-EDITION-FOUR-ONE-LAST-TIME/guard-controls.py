import pathlib,sys,json,copy,subprocess,tempfile,importlib.util,hashlib
q=pathlib.Path(sys.argv[1]).resolve();t=q/'archive/compiler/m2/editions/E4/tests'
sp=importlib.util.spec_from_file_location('judge',t/'run.py');j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j)
sha=lambda b:hashlib.sha256(b).hexdigest()
def classify(w,code,o):
 v,why=j.judge((0,len(w),sha(w)),code,o,b'')
 if (v=='incomplete' and o or why=='other bytes') and not w.startswith(o):
  if j.own_stop(w,o):v='incomplete'
  elif v=='incomplete':v='different'
 return v
def start(fam):
 d=dict(batch='guard589',start=fam,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool={'x':1,'zero':0,'empty':['tuple',[]],'yes':['case','option',2,1,'x']},admissions={'h':'x'},offered=['h'],builtin_pool=[],grant={'W':200,'C':20},declarations=[],selection=['d','r',1])
 f={'parameters':['p'],'sites':{'a':['literal','yes']},'root':'a'}
 if fam=='analysis':
  sites={'a':['local','d.p'],'r':['call','f',['a']],'b':['local','d.z.b0'],'e':['literal','zero'],'z':['case_of','r','option',[[1,'b']],'e']}
  defs={'d':{'parameters':['p'],'sites':sites,'root':'z'},'f':f}
 else:defs={'d':{'parameters':['p'],'sites':{'a':['local','d.p'],'b':['literal','zero'],'r':['prim','add',['a','b']]},'root':'r'}}
 d['program']={'entry':'d','definitions':defs};return d
def model(d,o):
 with tempfile.NamedTemporaryFile(dir=q) as f:
  f.write(json.dumps(d,separators=(',',':')).encode());f.flush();p=subprocess.run(['node',str(q/'delivery/model/blind.mjs'),f.name,o],capture_output=True,timeout=10)
  assert p.returncode==0,p.stderr
  return p.stdout
for fam in ('analysis','add'):
 for obs in ('ordinary','linked-exact'):
  d=start(fam);want=model(d,obs);s=copy.deepcopy(d);s['context']['schedule']={'selection':['d','r',1],'after':'hold','cause':'stack guard' if fam=='analysis' else 'memory guard'};r=model(s,obs)
  a=[json.loads(l) for l in r.splitlines()]
  for x in a:
   if 'start_context'in x:x['start_context']['schedule']='no-external-interruption'
   if fam=='add' and x.get('phase')=='HostStop':x['primitive']={'position_check':'unreached','result_source':'unreached','route':'unreached'}
  def encode(xs):return ''.join(j.dump(x)+'\n' for x in xs).encode()
  own=encode(a)
  variants=[('exact',own,'incomplete'),('partial',own[:-12],'incomplete')]
  if fam=='analysis':
   assert any(x.get('transition')=='analysis-subject-cut' for x in a)
   variants.append(('omitted-cut',encode([x for x in a if x.get('transition')!='analysis-subject-cut']),'different'))
  else:
   b=copy.deepcopy(a);next(x for x in b if x.get('phase')=='HostStop')['primitive']['route']='natural-add'
   variants.append(('ordered-route',encode(b),'different'))
  for n,out,due in variants:
   v=classify(want,3,out);print(json.dumps(dict(family=fam,observer=obs,case=n,expected=due,observed=v,exact=v==due,want_sha=sha(want),out_sha=sha(out))),flush=True)
