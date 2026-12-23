from controls import *
import io
z=zero_turn();g=z['program']['definitions']['g'];g['root']='let';g['sites'].update(let=['let','root','again'],again=['call','f',['arg']],arg=['local','g.p']);m=Model(z);assert m.scc['f']=={'f','g'};b=m.run();a=Model(z,'scope','all').run();assert b['terminal']==a['terminal']=={'result':0} and b['peak']==9 and m.rooms['g']>=22;print('zero-turn SCC',m.rooms,b['peak'],a['peak'],flush=True);(P/'ZERO-TURN-SCC.json').write_bytes(enc(dict(doc=z,rooms=m.rooms,base_peak=b['peak'],proposed_peak=a['peak'],fixed_group=m.rooms['g'],SCC=sorted(m.scc['f']))))
p=json.loads((P/'CONTROLS-MODEL.json').read_text());bins={k:(P/'../../q0378'/k/'build/evaluator').resolve() for k in BINS};assert all(sha(bins[k].read_bytes())==v for k,v in BINS.items());lock=(P/'../../loom-workshop-r5/build.lock').resolve();desk=lock.parent.parent/'queue-check.lock';rows=[]
for x in p:
 if x['key'] not in ('work','construction','before-quote','hold','commit'):continue
 d=x['doc'];m=x['base'];key=x['key'];policy=x['policy'];raw=enc(d);exe=bins[policy];t=time.monotonic()
 with desk.open('ab') as a,lock.open('ab') as b:
  fcntl.flock(a,fcntl.LOCK_EX);fcntl.flock(b,fcntl.LOCK_EX);fault=None;rc=None
  with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
   try:rc=subprocess.run([str(exe),d['batch']+'/'+d['start'],'linked-exact','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=TIME,preexec_fn=limits).returncode
   except subprocess.TimeoutExpired:fault='timeout'
   if o.tell()>=CAP or e.tell()>=CAP:fault='stream-cap'
   o.seek(0);e.seek(0);stdout=o.read();stderr=e.read()
 r=dict(key=key,policy=policy,exit=rc,cap=fault,stdout_sha256=sha(stdout),stdout_bytes=len(stdout),stderr_sha256=sha(stderr),stderr_bytes=len(stderr),input_sha256=sha(raw),child_s=round(time.monotonic()-t,6));
 if not fault and rc==0:
  z=records(io.BytesIO(stdout));q=z['projection'];r.update(projection=q,W=z['W'],C=z['C'],E=z['E'],peak=z['peak'],trace_equal=z['trace']==m['trace']);print(key,policy,q,flush=True)
  debit=[1,0] if key=='commit' else [0,0];avail=[d['grant']['W']-m['W'],d['grant']['C']-m['C']];r.update(expected_debit=debit,expected_available=avail);s=q.get('sample');r['status']='MATCH' if s=={'debit':debit,'available':avail} and z['trace']==m['trace'] and z['peak']==m['peak'] and not stderr else 'DIFF'
 else:r['status']='CAP' if fault else 'DIFF'
 (P/f'linked-{key}-{policy}.stdout').write_bytes(stdout);(P/f'linked-{key}-{policy}.stderr').write_bytes(stderr);rows.append(r)
(P/'LINKED-NATIVE.json').write_bytes(enc(rows));print('counts',Counter(r['status'] for r in rows),flush=True)
