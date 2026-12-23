"""Arity/operand-width minimal witnesses for 77/78, not byte-count minimality."""
import pathlib,sys,json,hashlib,os,fcntl,subprocess,importlib.util
import mutations
from candidates import start
q=pathlib.Path(sys.argv[1]).resolve();root=q.parent;d=q/'delivery';b=q/'mutbuild'
p=root/'loom-workshop-r5/prefix/bin/ocamlopt';lock=open(root/'loom-workshop-r5/build.lock','a')
env={**os.environ,'PATH':str(p.parent)+':'+os.environ['PATH']};sha=lambda x:hashlib.sha256(x).hexdigest()
def call(exe,raw,doc,observer):
 z=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],observer,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
 w={'observer':observer,'exit':z.returncode,'bytes':len(z.stdout),'sha256':sha(z.stdout)}
 assert z.returncode==0 and not z.stderr
 r=[json.loads(l) for l in z.stdout.decode().split('\n') if l]
 w['result']=r[-1]['projection']['result'];settled=next(t for t in reversed(r) if t.get('kind')=='private-event')['settled'];w['paid']=[1000-settled[0],1000-settled[1]];return w
cases=[(77,start('length-eight-zero',{'a':['tuple',['v']*8],'v':0},{'a':['local','d.p'],'r':['length','a']},'r'),8,[7,4]),(78,start('tuple-eight-zero',{'a':0},dict([(str(i),['local','d.p']) for i in range(8)]+[('r',['tuple',[str(i) for i in range(8)]])]),'r'),'⟨0,0,0,0,0,0,0,0⟩',[26,9])]
# s=8, j=8: W=17, C=9; prefix9.
(d/'MINIMIZE-FREEZE.md').write_text('Each semantic mutation is conditional on arity exactly 8. Choose eight repeated zero references to minimize both arity premise and payload natural width. Length entry/read/length total W7 C4. Tuple entry/eight reads/formation W26 C9. Tree position uniqueness needs eight local sites. No claim minimal document serialization. Freeze before run.\n')
for n,doc,val,price in cases:
 raw=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode();(d/'second/documents'/f"{doc['start']}.json").write_bytes(raw+b'\n')
 expected={}
 for o in ['ordinary','linked-exact']:
  z=call(q/'build/evaluator',raw,doc,o);assert z['result']==val and z['paid']==price;expected[o]={'exit':z['exit'],'bytes':z['bytes'],'sha256':z['sha256'],'result':val,'total_paid':price}
 with (d/'second/expected.jsonl').open('a') as f:f.write(json.dumps(dict(name=doc['start'],document=sha(raw+b'\n'),answers=expected),ensure_ascii=False)+'\n')
 # Same exact Fault source as prior boundary run: supplement module list must match.
 mutations.FIELDS.update({71:('method','width','widths','reverse','compare width evidence swapped; replaces M04 absent ordinal'),72:('phase','Stage','slots','reverse','formation slots reversed; replaces M13 missing kind at same depth'),73:('phase','Stage','slots','empty','formation slot list erased; replaces M14 missing kind at same depth'),74:('phase','Stage','reference','zero','formation reference numeric zero; replaces M36 absent formed field'),75:('kind','pre-entry','start','remove','pre-entry start identity omitted; replaces M58 absent start_context'),76:('after','commit','outstanding_at_stop','null','postcommit outstanding null instead of zero; replaces R10 invariant no-op')})
 # boundary was separate process importing original mutations, so prior boundary did NOT include supplemental cases.
 for k in range(71,77):mutations.FIELDS.pop(k,None)
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  text='let which = '+str(n)+'\n'+mutations.code();(b/'fault.ml').write_text(text)
  subprocess.run([str(p),'-opaque','-c','fault.ml'],cwd=b,env=env,check=True,timeout=60)
  subprocess.run([str(p),'-o','mutant','compat.cmx','nat.cmx','json.cmx','json_in.cmx','probe_switch.cmx','core.cmx','resolved_graph.cmx','arithmetic.cmx','fault.cmx','program.cmx','admission.cmx','driver.cmx'],cwd=b,env=env,check=True,timeout=60)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 prev=next(json.loads(l) for l in (d/'BOUNDARY-RESULTS.jsonl').read_text().splitlines() if json.loads(l)['id']==n)
 actual=sha((b/'mutant').read_bytes());assert actual==prev['image_sha256']
 got=[call(b/'mutant',raw,doc,o) for o in ['ordinary','linked-exact']]
 assert all(g['sha256']!=expected[g['observer']]['sha256'] for g in got)
 with (d/'MINIMIZED.jsonl').open('a') as f:f.write(json.dumps({'id':n,'image_sha256':actual,'name':doc['start'],'actual':got,'expected':expected},ensure_ascii=False)+'\n')
