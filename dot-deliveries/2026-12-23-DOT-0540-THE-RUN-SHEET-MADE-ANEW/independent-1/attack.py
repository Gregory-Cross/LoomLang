import pathlib,json,sys,subprocess,time,os,hashlib,shutil,threading
import run_sheet as rs
P=pathlib.Path;root=P(__file__).resolve().parent
raw=rs.wire({'batch':'review','start':'case','context':{'schedule':'no-external-interruption'},'program':{'entry':'d'},'grant':{'W':10,'C':10},'offered':[], 'selection':['d','r',1]})
(root/'input.json').write_bytes(raw)
emitter=root/'emitter.py'
emitter.write_text('''import sys, json, os, subprocess, time, signal
raw=sys.stdin.buffer.read();d=json.loads(raw);o=sys.argv[2];mode=sys.argv[1]
lab={'batch':d['batch'],'start':d['start'],'observer':o}
ctx={**d['context'],'entry':d['program']['entry'],'grant':d['grant'],'offered':d['offered'],'selection':d['selection']}
event={**lab,'kind':'private-event','start_context':ctx}
if mode in ('stop-then-result','stop-then-event'): event['terminal']={'stop':{'axis':'work'}}
if mode=='fake-complete': event['terminal']={'stop':{'axis':'work'}}
proj={**lab,'kind':'public-projection','private_projection_accesses':[],'projection':{'result':7,'public_actions':[],'later_readable_state':{}}}
def put(x): sys.stdout.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\\n');sys.stdout.flush()
if mode=='refusal': sys.stderr.write('document error: not actually checked\\n');sys.exit(2)
if mode=='signal': os.kill(os.getpid(),signal.SIGTERM)
if mode=='descendant': subprocess.Popen([sys.executable,'-c','import time;time.sleep(2)'])
put(event)
if mode=='stop-then-event':put({**event,'terminal':{'commit':{}}})
if mode=='no-terminal':sys.exit(0)
if mode=='wrong-label':proj['start']='other'
if mode=='wrong-grant':pass
if mode=='duplicate':sys.stdout.write('{"kind":"public-projection","kind":"public-projection"}\\n');sys.exit(0)
if mode=='no-lf':sys.stdout.write(json.dumps(proj,sort_keys=True,separators=(',',':')));sys.exit(0)
if mode=='crlf':sys.stdout.buffer.write((json.dumps(proj,sort_keys=True,separators=(',',':'))+'\\r\\n').encode());sys.exit(0)
if mode=='stderr-fatal':sys.stderr.write('fatal: run aborted\\n')
put(proj)
''')
res={}
for mode in ['fake-complete','stop-then-result','stop-then-event','no-terminal','wrong-label','duplicate','no-lf','crlf','refusal','signal','stderr-fatal','descendant']:
 p=root/('gen-'+mode);t=time.monotonic()
 s,l=rs.run(p,root/'input.json','ordinary',[sys.executable,mode,'{observer}'],emitter,timeout=.2 if mode=='descendant' else 5)
 rc=subprocess.run([sys.executable,str(root/'run_sheet.py'),'check',str(p)],capture_output=True,text=True)
 res[mode]={'ending':s['ending'],'exit':s['exit'],'timed_out':s['timed_out'],'check_exit':rc.returncode,'elapsed':round(time.monotonic()-t,3),'inspection_error':l.error}
# Race same destination: two independent CLI children. One generation only.
p=root/'race';cmd=[sys.executable,str(root/'run_sheet.py'),'run',str(p),str(root/'input.json'),'ordinary','--script',str(emitter),'--',sys.executable,'fake-complete','{observer}'];children=[subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for i in range(2)];res['race']={'exits':[x.wait() for x in children], 'sheet_exists':(p/'run.json').exists()}
# One swapped data file must not pass even with valid form.
p=root/'gen-fake-complete';orig=(p/'record.jsonl').read_bytes();(p/'record.jsonl').write_bytes(orig.replace(b'"result":7',b'"result":8'))
r=subprocess.run([sys.executable,str(root/'run_sheet.py'),'check',str(p)],capture_output=True);res['swap-record']={'exit':r.returncode};(p/'record.jsonl').write_bytes(orig)
# Different interpreter/script bytes, same output. Does "check -- replay" indicate difference?
new=root/'emitter-copy.py';new.write_bytes(emitter.read_bytes()+b'\n# different measured file\n')
r=subprocess.run([sys.executable,str(root/'run_sheet.py'),'check',str(p),'--script',str(new),'--',sys.executable,'fake-complete','{observer}'],capture_output=True,text=True);res['different-build-same-output']={'exit':r.returncode,'warned': 'DIFFERENT build' in r.stdout}
print(json.dumps(res,indent=2))
