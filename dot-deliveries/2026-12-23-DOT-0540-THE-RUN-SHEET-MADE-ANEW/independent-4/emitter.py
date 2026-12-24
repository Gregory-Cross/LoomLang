import sys,json,subprocess,time,os,signal
raw=sys.stdin.buffer.read();d=json.loads(raw);mode=sys.argv[1];o=sys.argv[2];lab={'batch':d['batch'],'start':d['start'],'observer':o};ctx={**d['context'],'entry':d['program']['entry'],'grant':d['grant'],'offered':d['offered'],'selection':d['selection']}
def out(x): print(json.dumps(x,sort_keys=True,separators=(',',':')),flush=True)
def event(occ='entry',phase='Commit',before=0,stop=False):
 e={**lab,'kind':'private-event','start_context':ctx,'definition':d['program']['entry'],'occurrence':occ,'site':d['program']['entry']+'.'+occ,'event':'entry' if occ=='entry' else 'local','phase':phase,'visit':1,'activation':None if occ=='entry' else 1,'source':{},'fragments':[],'committed_pair':[1,0],'committed_prefix_before':before,'committed_prefix_after':before+int(phase=='Commit')}
 t={}
 if phase=='Commit':t['commit']={k:e[k] for k in ('definition','occurrence','site','visit')};t['commit']['activation']=1;t['commit']['commit_ordinal']=before+1
 if stop:t['stop']={**{k:e[k] for k in ('definition','occurrence','site','visit')},'axis':'work','limiting_scope':'serial-root','phase':e['phase']}
 e['terminal']=t;return e
if mode=='signal':os.kill(os.getpid(),signal.SIGTERM)
if mode=='refusal':sys.stderr.write('document error: synthetic\n');sys.exit(2)
if mode=='descendant':subprocess.Popen([sys.executable,'-c','import time;time.sleep(2)'])
if mode=='stop-then-result':out(event(phase='WorkCheck',stop=True))
elif mode=='stop-then-event':out(event(phase='WorkCheck',stop=True));out(event('a'))
elif mode=='missing-terminal':e=event();del e['terminal'];out(e)
elif mode=='paid-cut':out(event(stop=True))
elif mode in ('cut','wrong-scope'):
 e=event(phase='WorkCheck',stop=True)
 if mode=='wrong-scope':e['terminal']['stop']['limiting_scope']='wrong'
 out(e)
elif mode in ('scheduled','scheduled-no-stage'):
 e=event();z={**{k:e[k] for k in ('definition','occurrence','site','visit')},'cause':'test','after':'commit','phase':'HostStop','committed_prefix':e['committed_prefix_after'],'committed_pair':e['committed_pair'],'outstanding_at_stop':[0,0]};
 if mode=='scheduled':z['scheduled_stage']='after_commit'
 e['terminal']['stop']=z;out(e)
elif mode=='prefix-rewind':out(event());out(event('a',before=0))
else:out(event())
if mode=='no-terminal':sys.exit(0)
if mode=='stderr-fatal':sys.stderr.write('fatal: run aborted\n')
p={**lab,'kind':'public-projection','private_projection_accesses':[],'projection':{'result':7,'public_actions':[],'later_readable_state':{}}}
if mode in ('scheduled','scheduled-no-stage'):p['projection'].pop('result');p['projection']['stop']={'cause':'test'}
if mode in ('paid-cut','cut','wrong-scope'):p['projection'].pop('result');p['projection']['stop']={'axis':'work'}
if mode=='wrong-label':p['start']='different'
if mode=='duplicate':print('{"kind":"public-projection","kind":"public-projection"}');sys.exit(0)
if mode=='no-lf':sys.stdout.write(json.dumps(p,sort_keys=True,separators=(',',':')));sys.exit(0)
if mode=='crlf':sys.stdout.buffer.write((json.dumps(p,sort_keys=True,separators=(',',':'))+'\r\n').encode());sys.exit(0)
out(p)
