import importlib.util,json,pathlib,os,sys,tempfile,shutil,subprocess,time
from page_checker import inspect
root=pathlib.Path(sys.argv[1]).resolve()
p=root/'inputs/cloud-deliveries/2026-12-23-run-sheet/tool/run_sheet.py'
spec=importlib.util.spec_from_file_location('sheet',p);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
player=root/'player'; subprocess.run(['gcc','-O2','-o',str(player),str(root/'delivery/player.c')],check=True)
with tempfile.TemporaryDirectory(dir=root) as d:
 d=pathlib.Path(d); start=d/'start.json';start.write_bytes((root/'inputs/docs/start/first.json').read_bytes())
 doc=json.loads(start.read_bytes()); labels={k:doc[k] for k in ('batch','start')};labels['observer']='ordinary'
 def line(kind='public-projection',**kw):return json.dumps({**labels,'kind':kind,**kw}).encode()+b'\n'
 good=line(projection={'result':7}); path=d/'response';os.environ['OUTFILE']=str(path)
 tests=[
 ('healthy','read',good),('last-byte-not-lf','read',good[:-1]+b'X'),('no-lf','read',good[:-1]),
 ('no-projection','read',line()),('null-projection','read',line(projection=None)),('empty-projection','read',line(projection={})),
 ('invalid-utf8','read',good.replace(b'7',b'\xff')),('two-ends','read',good+good),('empty','read',b''),
 ('stderr','stderr',good),('wrong-exit','badexit',good),('refusal','refuse',b''),('fatal','fatal',b''),
 ('signal','signal',b''),('unread','unread',good),('seek-without-read','seek',good),
 ('child','child',good),('short-cap','flood',b''),('time-cap','sleep',good),('disk-diagnostic','space',b''),
 ('stop-cause','read',line(projection={'stop':{'cause':'unexpected'}})),('wrong-start','read',good.replace(b'first',b'other')),
 ('duplicate-member','read',good.replace(b'"kind":',b'"kind":"x","kind":')),
 ('no-report','read',line('pre-entry'))]
 for i,(name,mode,data) in enumerate(tests):
  os.environ['MODE']=mode; path.write_bytes(data);r.MOST=1000 if mode=='flood' else 64_000_000;r.SECONDS=.1 if mode=='sleep' else 60
  folder=d/str(i)
  try:
   s,why,digest=r.run(start,folder,player)
   print(name,s['ended'],inspect(folder),'exit',s['exit'],'taken',s['taken'],flush=True)
  except Exception as e:print(name,'error',type(e).__name__,flush=True)
 # Same exact executable, start, output and exit. On second run don't read at all.
 path.write_bytes(good);os.environ['MODE']='read'; folder=d/'replay';s,_,_=r.run(start,folder,player)
 os.environ['MODE']='unread'
 result=r.check(folder,player);print('REPLAY-UNREAD verdict',result[0]['ended'],flush=True)
 # Capture file change after seal, coherent draft vs external digest.
 (folder/'record.jsonl').write_bytes(good+b'\n')
 try:r.check(folder);print('tampered record ACCEPT')
 except ValueError:print('tampered record REFUSED')
 # Two writers to same folder; second must refuse.
 os.environ['MODE']='read'
 try:r.run(start,folder,player);print('existing folder ACCEPT')
 except FileExistsError:print('existing folder REFUSED')
