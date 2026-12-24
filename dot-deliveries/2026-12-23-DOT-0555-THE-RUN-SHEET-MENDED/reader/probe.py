import sys, hashlib, pathlib, tempfile, json, contextlib, io
P=pathlib.Path
sys.path.insert(0,str(P(__file__).resolve().parents[1]/'delivery'))
import run_sheet as r
assert hashlib.sha256(P(r.__file__).read_bytes()).hexdigest()=='76d848af5e7daf15773ada6bb4cdd023481f03acef558b0f7faaf0420ff9ab99'
r.LEAD=[sys.executable] # explicit test hook in frozen candidate
d={"batch":"B","start":"s","context":{"schedule":"no-external-interruption"},"grant":{"W":4,"C":0}}
def row(k,**kw): return dict(batch='B',start='s',observer='ordinary',kind=k,**kw)
def enc(*rows):return b''.join(json.dumps(x).encode()+b'\n' for x in rows)
end=row('public-projection',projection={'result':7})
ev=row('private-event',committed_prefix_before=0,committed_prefix_after=1)
pre=row('pre-entry',report={'cause':'dummy'})
cases=[
 ('healthy-framing',enc(ev,end),b'',0,'read','finished'),
 ('missing-LF',enc(end)[:-1],b'',0,'read','unfinished'),
 ('two-ends',enc(end,end),b'',0,'read','unfinished'),
 ('nonzero-exit',enc(end),b'',1,'read','unfinished'),
 ('complaint',enc(end),b'note\n',0,'read','unfinished'),
 ('input-unread',enc(end),b'',0,'none','unfinished'),
 ('input-short',enc(end),b'',0,'one','unfinished'),
 ('legal-report',enc(pre),b'',0,'read','refused'),
 ('report-after-event',enc(ev,pre),b'',0,'read','unfinished'),
 ('no-result',enc(row('public-projection',projection={})),b'',0,'read','unfinished'),
 ('conflicting-result',enc(row('public-projection',projection={'result':7,'stop':{}})),b'',0,'read','unfinished'),
 ('unscheduled-cause',enc(row('public-projection',projection={'stop':{'cause':'timer'}})),b'',0,'read','unfinished'),
 ('prefix-hole',enc(row('private-event',committed_prefix_before=2,committed_prefix_after=3),end),b'',0,'read','unfinished'),
 ('prefix-backward',enc(ev,row('private-event',committed_prefix_before=1,committed_prefix_after=0),end),b'',0,'read','unfinished'),
 ('duplicate-kind',b'{"batch":"B","start":"s","observer":"ordinary","kind":"private-event","kind":"public-projection","projection":{"result":7}}\n',b'',0,'read','unfinished'),
 ('non-json-number',b'{"batch":"B","start":"s","observer":"ordinary","kind":"public-projection","projection":{"result":NaN}}\n',b'',0,'read','unfinished'),
 ('ordinary-refusal',b'',b'bad document\n',2,'read','refused'),
 ('ocaml-crash',b'',b'Fatal error: exception Out_of_memory\n',2,'read','unfinished'),
 ('diagnostic-only-no-read',b'',b'bad document\n',2,'none','unfinished'),
 ('seek-end',enc(end),b'',0,'seek','finished'), # explicitly excluded from promise
]
with tempfile.TemporaryDirectory(prefix='q0555-reader-',dir=P(__file__).parent) as tmp:
 p=P(tmp); st=p/'start.json';st.write_text(json.dumps(d))
 def create(name, out,err,status,how):
  f=p/(name+'.py')
  action={'read':'sys.stdin.buffer.read()','one':'os.read(0,1)','none':'pass','seek':'os.lseek(0,0,2)'}[how]
  f.write_text(f'import os,sys\n{action}\nos.write(1,{out!r})\nos.write(2,{err!r})\nsys.exit({status})\n')
  return f
 for name,out,err,status,how,want in cases:
  f=create(name,out,err,status,how);dest=p/name
  s,why,sha=r.run(st,dest,f)
  with contextlib.redirect_stdout(io.StringIO()): l,_,_=r.check(dest); a,_,_=r.check(dest,f)
  print(name,'expected='+want,'actual='+s['ended'],'local='+l['ended'],'replay='+a['ended'],'exit='+str(s['exit']),'taken='+str(s['taken']),f'match={want==s["ended"]}')
 # existing destination never overwritten, no symlink following
 good=p/'healthy-framing';original=(good/'run.json').read_bytes()
 f=p/'healthy-framing.py'
 try:r.run(st,good,f); print('existing DESTINATION ACCEPTED')
 except (ValueError,OSError):print('existing rejected; bytes unchanged',original==(good/'run.json').read_bytes())
 link=p/'linked';link.symlink_to(good,target_is_directory=True)
 try:r.run(st,link,f);print('symlink DESTINATION ACCEPTED')
 except (ValueError,OSError):print('symlink rejected; bytes unchanged',original==(good/'run.json').read_bytes())
 # replay observes same shape and bytes but different input position
 other=create('other',enc(ev,end),b'',0,'one')
 try:r.check(good,other);print('short-read replay ACCEPTED')
 except ValueError as e:print('short-read replay rejected',e)
 # ordinary changed file
 (good/'record.jsonl').write_bytes(b'changed')
 try:r.check(good);print('changed record ACCEPTED')
 except ValueError as e:print('changed record rejected',e)
