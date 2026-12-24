import panel,json,sys,hashlib,pathlib
q=panel.q;ed,rev=sys.argv[1:3];sys.path.insert(0,str(q/(ed+'-fixed' if rev=='after' else ed)/'compiler/m2/machine'));import a1_emit
names={'refuses-a-program-as-text','refuses-an-empty-site-form','refuses-no-build','refuses-no-entry','refuses-no-parameters','refuses-no-patterns','refuses-no-root-no-rules','refuses-sites-as-list'}
p=q/'inputs/cloud-deliveries/2026-12-23-what-tests-miss/patches/18-what-tests-miss.patch'
lines=p.read_text().split('diff --git a/compiler/m2/editions/E4/tests/starts.jsonl',1)[-1].splitlines()
found={}
for line in lines:
 if not line.startswith('+{'):continue
 try:d=json.loads(line[1:])
 except ValueError:continue
 if d.get('start') in names:found[d['start']]=line[1:].encode()+b'\n'
assert set(found)==names,(names-set(found))
for n,raw in sorted(found.items()):
 if ed=='e3':
  d=json.loads(raw);d['context']['descriptors']['profile']='a3b-pair';raw=panel.encode(d)
 r={'name':n,'sha256':hashlib.sha256(raw).hexdigest()}
 for fn in ('emit','prepare'):
  try:getattr(a1_emit,fn)(raw,'production' if fn=='emit' else 'ordinary')
  except ValueError as e:r[fn]='REFUSE '+str(e)
  except Exception as e:r[fn]='CRASH '+type(e).__name__+':'+str(e)
  else:r[fn]='ACCEPT'
 print(json.dumps(r))
