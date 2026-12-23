"""Finite author-side output-only regression campaign. Reads frozen approved screen.
No noneligible variant can be built. All inputs are exact existing public blobs.
Usage: python -B campaign.py Q0326  (scratch directory with bound inputs and delivery).
"""
from pathlib import Path
import argparse, collections, fcntl, gzip, hashlib, json, os, re, resource, shutil, subprocess, tempfile, time
A=argparse.ArgumentParser();A.add_argument('scratch',type=Path);Q=A.parse_args().scratch.resolve();D=Q/'delivery';W=Q/'work';S=Q/'suite';B=Q.parent/'workshop-base/build';P=next((Q/'inputs/dot-deliveries').glob('*0304*'));PFX=Q.parent/'loom-workshop-r5/prefix';LOCK=Q.parent/'loom-workshop-r5/build.lock';CAP=8_000_000;OBS=('ordinary','linked-exact');SHA=lambda b:hashlib.sha256(b).hexdigest();BASE='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad';SRC='c346513d113660a600c675b810f1fa84004e28afa1836ee5ac089f0b15c458d9';SAFE=set('M095 M098 M099 M100 M102 M103 M104 M105 M106 M107 M108 M121 M123 M127 M147 M149 M150 M151 M159 M163 M173 M174 M175'.split());ACTIVE_LIMIT=300
assert SHA((B/'evaluator').read_bytes())==BASE and SHA((B/'program.ml').read_bytes())==SRC
screen={r['id']:r for r in json.load((D/'SCREEN.json').open())};assert {m for m,r in screen.items() if r['scope']=='eligible-output-only'}==SAFE
meta={r['id']:r for r in json.load((P/'MUTATIONS.json').open()) if r['id'] in SAFE};assert set(meta)==SAFE
# Set archive raw bytes and expected descriptors. Never infer refused grounds from expected values.
setrows=list(map(json.loads,(S/'set/EXPECTED.jsonl').open()));assert len(setrows)==132
setrecords={(n,o):s.encode('utf-8') for n,o,s in map(json.loads,gzip.open(S/'set/records-today.jsonl.gz','rt'))}
setbank=[]
for r in sorted(setrows,key=lambda t:t['name']):
 b=(S/'set'/(r['name']+'.json')).read_bytes();assert SHA(b)==r['document_sha256'];setbank.append((r['name'],b,r))
chosen=json.load((P/'CHOSEN.json').open())['selected_documents'];assert len(chosen)==52
extrabank=[]
for r in sorted(chosen,key=lambda t:t['id']):
 b=(P/'chosen-starts'/(r['id']+'.json')).read_bytes();assert SHA(b)==r['sha256'];extrabank.append((r['id'],b,r))
# Explicitly chosen panel bytes are fixed before outcomes; no input synthesis.
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def grounds(err):
 m=re.search(rb'has (\d+) pre-entry faults',err);return int(m[1]) if m else None
def run(exe,b,o):
 d=json.loads(b);key=d.get('fixture_key',d['batch']+'/'+d['start'])+('/'+d['reading'] if 'reading' in d else '')
 tic=time.monotonic();result={'code':None,'cap':None}
 with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
  try:p=subprocess.run([str(exe),key,o,'program-stdin',str(len(b))],input=b,stdout=out,stderr=err,timeout=2,preexec_fn=limit);result['code']=p.returncode
  except subprocess.TimeoutExpired:result['cap']='timeout'
  if out.tell()>CAP or err.tell()>CAP:result['cap']='stream-cap'
  if result['code'] is not None and result['code']<0:result['cap']=result['cap'] or 'signal'
  out.seek(0);err.seek(0);a=out.read();e=err.read()
 result.update(stdout_sha=SHA(a),stderr_sha=SHA(e),bytes=len(a),stderr_bytes=len(e),grounds=grounds(e),wall_s=round(time.monotonic()-tic,6));return result,a,e
# Only a changed delivered record/expected refusal is a notice. Any tool error/cap remains noncomparable.
def first_line(a,b):
 aa=a.split(b'\n');bb=b.split(b'\n')
 for i,(x,y) in enumerate(zip(aa,bb),1):
  if x!=y:
   try:
    xx,yy=json.loads(x),json.loads(y)
    def diff(u,v,path=''):
     if type(u) is dict and type(v) is dict:
      for k in sorted(u.keys()|v.keys()):
       if k not in u or k not in v:return path+'/'+k
       if u[k]!=v[k]:return diff(u[k],v[k],path+'/'+k)
     elif type(u) is list and type(v) is list:
      if len(u)!=len(v):return path+'/length'
      for z,(k,w) in enumerate(zip(u,v)):
       if k!=w:return diff(k,w,path+'/'+str(z))
     return path or '(serialized bytes)'
    return i,diff(xx,yy),xx.get('event',xx.get('transition',xx.get('kind')))
   except (ValueError,TypeError,AttributeError):return i,'(nonidentical line bytes)',None
 return min(len(aa),len(bb)), '(stream length)',None
def writeone(f,r):f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
def valid_stream(b):
 try:
  if not b or not b.endswith(b'\n'):return False
  rr=[json.loads(l) for l in b.split(b'\n')[:-1]]
  return rr[-1]['kind'] in ('pre-entry','public-projection') and sum(x.get('kind') in ('pre-entry','public-projection') for x in rr)==1
 except (TypeError,ValueError,IndexError,KeyError):return False
def cmp(r,out,err,want,old):
 if r['cap'] or r['code'] not in (0,2):return 'unknown',None
 if r['code']==0 and not valid_stream(out):return 'unknown',None
 if r['code']==2 and out:return 'unknown',None
 if r['code']!=want['exit']:return 'notice',('exit',want['exit'],r['code'])
 if r['code']==2:
  return ('notice',('grounds',want['grounds'],r['grounds'])) if want['grounds']!=r['grounds'] else ('same',None)
 assert SHA(old)==want['sha256']
 return ('notice',first_line(old,out)) if old!=out else ('same',None)
def main():
 active=0.;extra={};hist_ok=True;lock=LOCK.open('a')
 # Capped, exact baseline bytes of chosen candidates: compare all historical SHA and exits, then preserve raw in scratch.
 basefile=W/'chosen-baseline.jsonl';store=W/'base-raw';store.mkdir(exist_ok=True)
 with basefile.open('w') as f:
  for name,b,r in extrabank:
   for j,o in enumerate(OBS):
    fcntl.flock(lock,fcntl.LOCK_EX);tic=time.monotonic()
    try:a,raw,err=run(B/'evaluator',b,o)
    finally:active+=time.monotonic()-tic;fcntl.flock(lock,fcntl.LOCK_UN)
    historical=r['observations'][j]
    valid=a['cap'] is None and ((a['code']==0 and valid_stream(raw)) or (a['code']==2 and not raw))
    if 'exit' in historical:
     strength='byte-and-exit';match=(a['code']==historical['exit'] and a['stdout_sha']==historical['sha'] and a['stderr_sha']==historical['stderr_sha'] and a['cap'] is None)
    else:
     strength='stdout-and-semantic-fields';assert historical['observer']==o
     if valid and a['code']==0:
      rr=[json.loads(line) for line in raw.split(b'\n')[:-1]];pp=rr[-1]['projection'];ee=[x for x in rr if x['kind']=='private-event'];obs={'outcome':'return' if 'result' in pp else pp.get('stop',{}).get('axis'),'result':pp.get('result'),'paid':[sum(x['event_debit'][i] for x in ee) for i in range(2)],'paid_events':sum(x['committed_prefix_after']-x['committed_prefix_before'] for x in ee)}
      if o=='linked-exact':obs['linked']=[pp['selected_debit'],pp['available']]
      match=(obs==historical['observed']==historical['expected'] and a['stdout_sha']==historical['sha256'])
     else:match=False
    hist_ok &= match and valid
    writeone(f,{'id':name,'observer':o,'doc_sha':SHA(b),'historical_match':match,'historical_strength':strength,'valid':valid,**a});(store/(name+'-'+o+'.out')).write_bytes(raw)
    extra[name,o]=({'exit':a['code'],'sha256':a['stdout_sha'] if a['code']==0 else None,'grounds':a['grounds']},raw) if valid else None
 # Avoid running against a changed/invalid baseline; no tuning.
 if not hist_ok:print('CHOSEN BASELINE MISMATCH/UNKNOWN; STOP native mutation campaign');return
 print('52 chosen starts, 96 historical full channel/exit and 8 historical stdout+semantic checks match',flush=True)
 variants=W/'variants';variants.mkdir(exist_ok=True);base=(B/'program.ml').read_text();opt=PFX/'bin/ocamlopt';environment=dict(os.environ);environment['PATH']=str(PFX/'bin')+':'+environment['PATH']
 with (W/'measurements.jsonl').open('w') as f,(W/'variant-status.jsonl').open('w') as stat:
  for m in sorted(SAFE):
   if active>=ACTIVE_LIMIT:writeone(stat,{'id':m,'status':'NOT RUN-total-cap'});continue
   row=meta[m];parts=base.splitlines(keepends=True)
   for e in row['edits']:
    n=e['line']-1;assert parts[n].count(e['old'])==1;parts[n]=parts[n].replace(e['old'],e['new'],1)
   image=''.join(parts).encode();assert SHA(image)==row['source_sha256']==screen[m]['mutated_source_sha256']
   stage=variants/m;stage.mkdir();
   for p in B.iterdir():
    if p.suffix in ('.ml','.mli','.o','.cmx','.cmi'):shutil.copyfile(p,stage/p.name)
   (stage/'program.ml').write_bytes(image);exe=stage/'evaluator';cmds=[[str(opt),'-open','Compat','-c','program.ml'],[str(opt),'-open','Compat','-c','driver.ml'],[str(opt),'-o','evaluator',*[s+'.cmx' for s in 'compat nat json json_in probe_switch core resolved_graph arithmetic program admission driver'.split()]]]
   fcntl.flock(lock,fcntl.LOCK_EX);tic=time.monotonic();st='built';logs=[]
   try:
    for cmd in cmds:
     try:p=subprocess.run(cmd,cwd=stage,env=environment,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30);logs.append(p.stdout.decode('utf8','replace').replace(str(Q.parent),'[scratch]'));assert p.returncode==0
     except (subprocess.TimeoutExpired,AssertionError):st='build-unknown';break
   finally:buildtime=time.monotonic()-tic;active+=buildtime;fcntl.flock(lock,fcntl.LOCK_UN)
   writeone(stat,{'id':m,'status':st,'source_sha256':SHA(image),'binary_sha256':SHA(exe.read_bytes()) if st=='built' else None,'wall_s':round(buildtime,6),'compiler_messages':''.join(logs)[:2000]})
   if st!='built':continue
   for bank,entries in [('set',setbank),('chosen',extrabank)]:
    if bank=='chosen' and (not fullmiss):break
    caught=False;unknown=False;n=0
    for name,b,r in entries:
     for o in OBS:
      if active>=ACTIVE_LIMIT:break
      if bank=='set':want=r['today'][o];old=setrecords.get((name,o),b'')
      else:want,old=extra[name,o]
      fcntl.flock(lock,fcntl.LOCK_EX);tic=time.monotonic()
      try:a,out,err=run(exe,b,o)
      finally:active+=time.monotonic()-tic;fcntl.flock(lock,fcntl.LOCK_UN)
      status,location=cmp(a,out,err,want,old);n+=1;caught|=status=='notice';unknown|=status=='unknown'
      writeone(f,{'id':m,'bank':bank,'document':name,'observer':o,'doc_sha':SHA(b),'classification':status,'first_difference':location,'expected_sha':want['sha256'],'expected_exit':want['exit'],'expected_grounds':want['grounds'],**a})
      if bank=='set' and caught:break
     if (bank=='set' and caught) or active>=ACTIVE_LIMIT:break
    fullmiss=(bank=='set' and not caught and not unknown and n==264)
    writeone(stat,{'id':m,'bank':bank,'cells':n,'planned':len(entries)*2,'noticed':caught,'unknown':unknown,'status':'noticed' if caught else 'missed' if n==len(entries)*2 and not unknown else 'incomplete','active_s':round(active,3)})
    if bank=='set':print(m,'set',n,'noticed' if caught else 'missed' if fullmiss else 'incomplete',flush=True)
    else: print(m,'chosen',n,'noticed',caught,flush=True)
 print('ACTIVE',round(active,3),flush=True)
if __name__=='__main__':main()
