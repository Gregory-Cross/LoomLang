import importlib.util,os,sys,pathlib,tempfile,threading,time,json,errno
P=pathlib.Path; root=P(sys.argv[1]).resolve(); spec=importlib.util.spec_from_file_location('sheet',root/'inputs/cloud-deliveries/2026-12-23-run-sheet/tool/run_sheet.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
with tempfile.TemporaryDirectory(dir=root) as tmp:
 d=P(tmp); start=d/'start';start.write_bytes((root/'inputs/docs/start/first.json').read_bytes()); output=d/'response';output.write_bytes(b'{"batch":"mine","start":"first","observer":"ordinary","kind":"public-projection","projection":{"result":7}}\n')
 player=root/'player'; os.environ['OUTFILE']=str(output);os.environ['MODE']='sleep'
 folder=d/'symlink-case';sentinel=d/'sentinel';sentinel.write_bytes(b'untouched')
 def change():
  while not folder.exists():time.sleep(.005)
  (folder/'record.jsonl').symlink_to(sentinel)
 th=threading.Thread(target=change);th.start()
 s,_,_=r.run(start,folder,player);th.join();print('destination-symlink',s['ended'],'sentinel_overwritten',sentinel.read_bytes()!=b'untouched')
 # Inject ENOSPC on second file.
 os.environ['MODE']='read';folder=d/'space-case';original=P.write_bytes
 def limited(self,data):
  if self==folder/'record.jsonl': raise OSError(errno.ENOSPC,'simulated')
  return original(self,data)
 P.write_bytes=limited
 try:r.run(start,folder,player);print('ENOSPC false success')
 except OSError as e:print('ENOSPC simulated refused',e.errno,'sheet_exists',(folder/'run.json').exists())
 finally:P.write_bytes=original
 # Two simultaneous same destination
 folder=d/'two'; answers=[]
 def runner():
  try:r.run(start,folder,player);answers.append('success')
  except OSError:answers.append('refuse')
 a,b=threading.Thread(target=runner),threading.Thread(target=runner);a.start();b.start();a.join();b.join();print('concurrent',sorted(answers))
