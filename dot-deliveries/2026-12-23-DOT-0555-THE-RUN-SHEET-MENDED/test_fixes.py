"""Four differential regressions, same fixtures run against original & mended module.
Portable regular-file collision; symlink test where privileges permit.
"""
import importlib.util,json,os,pathlib,sys,tempfile
P=pathlib.Path
START={'batch':'b','start':'s','context':{'schedule':'no-external-interruption'},'grant':{'W':9,'C':1}}
PLAYER='''import os,sys,json,time,subprocess
mode=os.environ['MODE']
if mode!='unread':sys.stdin.buffer.read() if mode!='seek' else os.lseek(0,0,os.SEEK_END)
line={'batch':'b','start':'s','observer':sys.argv[2],'kind':'public-projection','projection':{'result':7}}
if mode=='empty':line.pop('projection')
if mode=='conflict':line['projection']['stop']={'axis':'work'}
if mode=='report':line['kind']='pre-entry';line.pop('projection')
raw=(json.dumps(line)+'\\n').encode()
if mode=='badlf':raw=raw[:-1]+b'X'
if mode=='stderr':sys.stderr.buffer.write(b'x'*100000)
if mode=='child':subprocess.Popen([sys.executable,'-c','import time;time.sleep(1.5)'])
if mode=='exchange':open(sys.argv[0],'a').write('#changed\\n')
sys.stdout.buffer.write(raw)
'''
def load(path):
 spec=importlib.util.spec_from_file_location('candidate',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.LEAD[:]=[sys.executable,'-B'];return m
def checks(path,expect_new):
 r=load(path);out=[]
 def take(f,*a):
  try:return f(*a)[0]['ended']
  except (ValueError,OSError,KeyError,TypeError):return 'No'
 with tempfile.TemporaryDirectory() as td:
  p=P(td);player=p/'player.py';player.write_text(PLAYER);start=p/'start.json';start.write_bytes(json.dumps(START).encode())
  def run(mode,name):os.environ['MODE']=mode;return take(r.run,start,p/name,player)
  assert run('healthy','healthy')=='finished';out.append(('F1 missing LF',run('badlf','badlf'),'unfinished'))
  out.append(('F2 missing outcome',run('empty','empty'),'unfinished'));out.append(('F2 conflict',run('conflict','conflict'),'unfinished'))
  # Legacy pre-entry report missing; old KeyError becomes No. New should mark unfinished.
  out.append(('F2 missing report',run('report','report'),'unfinished'))
  assert run('healthy','replay')=='finished';os.environ['MODE']='unread';out.append(('F3 unread replay',take(r.check,p/'replay',player),'No'))
  ask=r.ask
  # An actor supplies a file to the pending destination between capture and save.
  def collision(raw,obs,program):
   q=ask(raw,obs,program);dest.mkdir(exist_ok=True);(dest/'record.jsonl').write_bytes(b'sentinel');return q
  r.ask=collision;dest=p/'collision';ans=run('healthy','collision');out.append(('F4 regular collision',(ans,(dest/'record.jsonl').read_bytes()==b'sentinel'),('No',True)));r.ask=ask
  sentinel=p/'sentinel';sentinel.write_bytes(b'sentinel');dest=p/'link'
  def link(raw,obs,program):
   q=ask(raw,obs,program);dest.mkdir(exist_ok=True);(dest/'record.jsonl').symlink_to(sentinel);return q
  # Preflight symlink privilege. Skip if unavailable (Windows often requires privilege).
  try:(p/'trylink').symlink_to(sentinel);(p/'trylink').unlink();allowed=True
  except OSError:allowed=False
  if allowed:
   r.ask=link;ans=run('healthy','link');out.append(('F4 symlink',(ans,sentinel.read_bytes()==b'sentinel'),('No',True)));r.ask=ask
  else:print('F4 symlink NOT RUN: no privilege')
  # Shortened safe stderr cap control, actual child output not mocked.
  r.MOST=1000;out.append(('stderr cap',run('stderr','stderr'),'unfinished'));r.MOST=64_000_000
  # This is a documented limitation, not something to "fix".
  out.append(('seek limitation',run('seek','seek'),'finished'))
  # Direct binary/script file change observed before/after.
  out.append(('program changed',run('exchange','exchange'),'No'));player.write_text(PLAYER)
  # Actual child in inherited session: only parent ending promised, not child proof.
  out.append(('child parent end',run('child','child'),'finished'))
  # POSIX directory exchange after open and before first file.
  if expect_new and os.name!='nt':
   old_open=os.open;dest=p/'rename';displaced=p/'displaced'
   def osopen(path,flags,*a,**kw):
    fd=old_open(path,flags,*a,**kw)
    if path==dest and flags & os.O_DIRECTORY:dest.rename(displaced);dest.mkdir()
    return fd
   os.open=osopen
   try:ans=run('healthy','rename');out.append(('renamed folder',(ans,not list(dest.iterdir())),('No',True)))
   finally:os.open=old_open
  # Simulate ENOSPC during publish, not a real filesystem quota.
  if expect_new and os.name!='nt':
   old_open=os.open
   def enospc(path,flags,*a,**kw):
    if path=='record.jsonl' and 'dir_fd' in kw:raise OSError(28,'simulated ENOSPC')
    return old_open(path,flags,*a,**kw)
   os.open=enospc
   try:ans=run('healthy','space');out.append(('simulated ENOSPC',(ans,not (p/'space/run.json').exists()),('No',True)))
   finally:os.open=old_open
  elif expect_new:print('rename fd / ENOSPC injection NOT RUN on Windows: POSIX dirfd API')
 for name,got,want in out:print(name,'PASS' if got==want else 'FAIL',repr(got))
 print('SUMMARY',sum(g==w for _,g,w in out),'/',len(out),'mended' if expect_new else 'draft')
 if expect_new:assert all(g==w for _,g,w in out)
 else:assert all(any(n.startswith(f) and g!=w for n,g,w in out) for f in ('F1','F2','F3','F4'))
if __name__=='__main__':checks(P(sys.argv[1]) if len(sys.argv)>1 else P(__file__).with_name('run_sheet.py'),len(sys.argv)==1 or sys.argv[2]=='new')
