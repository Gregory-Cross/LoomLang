import full,prior_faults,meeting_faults,tempfile,pathlib,json,sys
which=sys.argv[2];i=int(sys.argv[3]);n,f,a,b,k=(prior_faults.F if which=='prior' else meeting_faults.F)[i]
if which=='prior':
 docs=dict(full.stored('a4-pair'));cases={'fail':docs['a-failure-after-two-rejected-heads-names-three-arguments'],'match':docs['a-head-tests-every-tag-below-the-first'],'compound':docs['a-failure-after-two-rejected-heads-names-three-arguments'],'empty':json.loads((full.tree/'compiler/m2/editions/E3/tests/documents/a-head-without-child-asks-for-the-empty-tuple.json').read_bytes())};d=cases[k];d['context']['descriptors']['profile']='a4-pair'
else:d=full.meetings.meeting(int(k))
raw=full.rawdoc(d);bundle,_=full.au.bundle(raw,'production',None,0)
if bundle[f].count(a)!=1:print(json.dumps(dict(fault=n,status='NOT RUN',reason='mutation preimage count',count=bundle[f].count(a))));raise SystemExit()
with tempfile.TemporaryDirectory(dir=full.q,prefix='mutant-') as folder:
 for r in full.run_one(n,d,'fault-'+which,changed=(f,a,b),mutfolder=pathlib.Path(folder),observers=('ordinary',)):
  r.update(fault=n,recipe_file=f,recipe_before_sha=full.sha(a),recipe_after_sha=full.sha(b))
  r['caught']=r.get('model')=='complete' and r.get('model_ref')=='exact' and (r.get('native_ref')!='exact' or not r.get('live_clean') or r.get('native_exit')!=0)
  print(json.dumps(r,ensure_ascii=False,separators=(',',':')),flush=True)
