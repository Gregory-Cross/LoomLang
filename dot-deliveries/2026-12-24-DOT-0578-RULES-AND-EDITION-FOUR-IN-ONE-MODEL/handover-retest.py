import full,meeting_faults,tempfile,pathlib,json
d=full.meetings.meeting(8);d['grant']['W']=200000
for r in full.run_one('returning handover healthy',d,'handover-retest',observers=('ordinary',)):print(json.dumps(r,ensure_ascii=False),flush=True)
n,f,a,b,k=meeting_faults.F[8]
with tempfile.TemporaryDirectory(dir=full.q,prefix='mutant-retest-') as folder:
 for r in full.run_one(n,d,'handover-retest',changed=(f,a,b),mutfolder=pathlib.Path(folder),observers=('ordinary',)):
  r['caught']=r.get('model_ref')=='exact' and (r.get('native_ref')!='exact' or not r.get('live_clean') or r.get('native_exit')!=0);print(json.dumps(r,ensure_ascii=False),flush=True)
