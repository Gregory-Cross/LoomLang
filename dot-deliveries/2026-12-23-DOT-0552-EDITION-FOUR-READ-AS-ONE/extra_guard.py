import pathlib,json,hashlib,sys,importlib.util
r=pathlib.Path(sys.argv[1]);p=r/'work/compiler/m2/editions/E4/tests/run.py'
sp=importlib.util.spec_from_file_location('judge',p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
d=json.loads((r/'point-records.json').read_text());w=d['normal'].encode();g=d['own'].encode();a=g.splitlines(keepends=True)
h=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
for name,b,pred in [('wrong-tail',b''.join(a[:-1])+b'X','different'),('right-tail',b''.join(a[:-1])+a[-1][:11],'incomplete')]:
 v,why=m.judge((0,len(w),h(w)),0,b,b'')
 if (v=='incomplete' and b or why=='other bytes') and not w.startswith(b):
  own=m.own_stop(w,b)
  if own:v,why='incomplete',own
  elif v=='incomplete':v,why='different','wrong prefix'
 rows.append(dict(name=name,page=pred,runner=v,expected_sha=h(w),actual_sha=h(b),reason=why))
print(json.dumps(rows,indent=2))
