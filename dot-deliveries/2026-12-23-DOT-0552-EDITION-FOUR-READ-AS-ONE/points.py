import pathlib,hashlib,json,sys,importlib.util
r=pathlib.Path(sys.argv[1]);p=r/'work/compiler/m2/editions/E4/tests/run.py'
spec=importlib.util.spec_from_file_location('edition_judge',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
d=json.loads((r/'point-records.json').read_text());h=lambda b:hashlib.sha256(b).hexdigest()
def judge(want,code,out,err,expected_exit=0):
 w=(expected_exit,len(want),h(want));v,why=m.judge(w,code,out,err)
 # Exact main post-processing branch, bound run.py 191–196.
 if (v=='incomplete' and out or why=='other bytes') and not want.startswith(out):
  own=m.own_stop(want,out) if expected_exit==0 else None
  if own:v,why='incomplete','own stop: '+own
  elif v=='incomplete':v,why='different','wrong prefix'
 return v,why
a=d['normal'].encode();s=d['scheduled'].encode();g=d['own'].encode();ad=d['addnorm'].encode();ag=d['addown'].encode()
mut=json.loads(g.splitlines()[-1]);mut['projection']['selected_debit']=[99,99];wrong=b'\n'.join(g.splitlines()[:-1])+b'\n'+m.dump(mut).encode()+b'\n'
cases=[('P1-refused',a,2,b'',b'refuses the document','different',0),('P1-no-word',a,2,b'',b'','incomplete',0),
('P2-right-nonzero',a,3,a,b'','incomplete',0),('P2-right-zero',a,0,a,b'','match',0),
('P3-missing-row',a,3,b'',b'missing required row','incomplete',0),('P3-wrong-refusal',a,2,b'',b'refuses document','different',0),
('P4-own-memory',a,0,g,b'','incomplete',0),('P4-ordered-memory',s,0,s,b'','match',0),
('A1-memory-admitted',a,2,b'',b'out of memory','incomplete',0),('A2-memory-refused',b'',2,b'',b'out of memory','incomplete',2),
('A3-noise',a,2,b'',b'noise','incomplete',0),('A4-guard-wrong-projection',a,0,wrong,b'','different',0),
('A5-add-guard',ad,0,ag,b'','incomplete',0),('A7-ambiguous-prefix',a,0,b'{',b'','different',0),('A8-wrong-prefix',a,3,b'xx',b'','different',0)]
if d.get('anorm') and d.get('aown'):
 aa=d['anorm'].encode();gg=d['aown'].encode();xs=gg.splitlines();mut=b'\n'.join(x for x in xs if json.loads(x).get('transition')!='analysis-subject-cut')+b'\n'
 if mut!=gg:cases.append(('A6-missing-analysis-cut',aa,0,mut,b'','different',0))
out=[]
for name,w,code,b,e,pred,expected_exit in cases:
 v,why=judge(w,code,b,e,expected_exit)
 out.append(dict(name=name,predicted=pred,runner=v,agrees=pred==v,expected_sha=h(w),actual_sha=h(b),exit=code,stderr_text=e.decode(),reason=why))
print(json.dumps(out,indent=2))
