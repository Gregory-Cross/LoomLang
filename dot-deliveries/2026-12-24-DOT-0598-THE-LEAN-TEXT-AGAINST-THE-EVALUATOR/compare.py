"""Compare frozen Lean mathematical-run projections to records; publish counts/hashes only."""
import argparse,collections,csv,hashlib,json,lzma,os,subprocess,time,resource,selectors
from pathlib import Path
OBS=('ordinary','linked-exact')
def child_limit():
    c=4*1024**3
    resource.setrlimit(resource.RLIMIT_AS,(c,c))
def native_digest(cmd,data):
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=child_limit)
    try:
      try:p.stdin.write(data);p.stdin.close()
      except BrokenPipeError:pass
      sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,'out');sel.register(p.stderr,selectors.EVENT_READ,'err')
      h=hashlib.sha256();n=0;err=0;deadline=time.monotonic()+30;status=None
      try:
       while sel.get_map():
        delay=deadline-time.monotonic()
        if delay<=0:status='timeout';break
        e=sel.select(delay)
        if not e:status='timeout';break
        for k,_ in e:
         b=os.read(k.fd,65536)
         if not b:sel.unregister(k.fileobj);continue
         if k.data=='out':
          n+=len(b);h.update(b)
         else:err+=len(b)
         if n>64*1024*1024 or err>1024*1024:status='cap';break
        if status:break
       if status:p.kill()
       rc=p.wait(timeout=3)
       return status,rc,n,h.hexdigest()
      finally:sel.close()
    finally:
      if p.poll() is None:p.kill();p.wait()
      p.stdout.close();p.stderr.close()

def sha(b):return hashlib.sha256(b).hexdigest()
def projection(rs):
    if not rs:return {'end':['refused']}
    p=rs[-1]
    if p['kind']=='pre-entry':return {'end':['preentry',p['report']['cause']]}
    if p['kind']!='public-projection':return {'end':['incomplete']}
    ev=[r for r in rs if r['kind']=='private-event']
    p=p['projection']
    if 'result' in p:end=['return',p['result']]
    elif 'failure'in p:
        f=p['failure']['payload'];end=['failure',f['definition'],f['arguments']]
    else:
        t=ev[-1]['terminal']['stop']
        pl=[t['definition'],t['occurrence'],t['visit']]
        if 'axis' in p['stop']:end=['cut',p['stop']['axis'],pl]
        elif 'after'in t:end=['interrupt',p['stop']['cause'],pl,t['after'],t['outstanding_at_stop']]
        else:return {'end':['incomplete']}
    ledger=[[[e['definition'],e['occurrence'],e['visit']],e['event_debit']] for e in ev if e['committed_prefix_after']>e['committed_prefix_before']]
    paid=[sum(x[1][j] for x in ledger) for j in (0,1)]
    balance=[x-y for x,y in zip(ev[0]['initial'],paid)] if ev else None
    return dict(end=end,paid=paid,balance=balance,ledger=ledger,linked=[p['selected_debit'],p['available']] if 'available'in p else None,account=(ev[-1]['committed_pair']==paid if ev else paid==[0,0]))
def diff(a,b,obs):
    if b['end'][0] in ('incomplete','cap','adapter-error'):return 'outside-'+b['end'][0]
    for k in ('end','paid','balance','ledger','account','linked'):
        if k=='linked' and obs!='linked-exact':continue
        if k not in b:continue
        if a.get(k)!=b[k]:return k
    return 'agree-no-record' if b['end'][0]=='refused' else 'agree'
def archive(root):
    expect={}
    with (root/'expected.tsv').open() as f:
      for r in csv.DictReader(f,delimiter='\t'):expect[(r['name'],r['observer'])]=r
    with lzma.open(root/'records.jsonl.xz','rt',encoding='utf-8',newline='\n') as f:
      for line in f:
        n,o,t=json.loads(line);b=t.encode();e=expect[(n,o)]
        assert len(b)==int(e['bytes']) and sha(b)==e['sha256']
        yield n,o,projection([json.loads(l) for l in t.splitlines()]),sha(b)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',type=Path,default=Path('/tmp/loom-q0598'));ap.add_argument('--panel',choices=['archive','fresh','new','small','around','hand'],required=True)
    ap.add_argument('--first',type=int,default=0);ap.add_argument('--last',type=int,required=True)
    ap.add_argument('--lean',required=True);ap.add_argument('--model',required=True);ap.add_argument('--prior',type=Path,required=True);ap.add_argument('--ref',required=True)
    args=ap.parse_args();r=args.root
    arch=r/'compiler/m2/editions/E4/tests'
    source=arch/'starts.jsonl' if args.panel=='archive' else r/'data'/f'{args.panel}.jsonl'
    # LF only; preserves CR inside line and exact UTF-8 bytes
    docs=source.read_bytes().split(b'\n')[:-1][args.first:args.last]; n=len(docs)
    chunk=r/'data'/'chunk.jsonl';chunk.write_bytes(b'\n'.join(docs)+b'\n')
    cmd=[args.lean,'-j1','-s65536','--run','Compact598.lean',str(chunk)]
    lp=subprocess.run(cmd,cwd=r/'reference/lean/E4',capture_output=True,timeout=60,env={**os.environ,'LEAN_PATH':str(r/'olean')})
    if lp.returncode!=0:
      print('Lean nonzero',lp.returncode,sha(lp.stdout),sha(lp.stderr),'bytes',len(lp.stdout),len(lp.stderr));return 1
    try: ls=list(map(json.loads,lp.stdout.splitlines()));assert len(ls)==n
    except Exception:print('Lean output invalid',sha(lp.stdout),len(lp.stdout));return 1
    counts=collections.Counter(); mistakes=[]
    if args.panel=='archive':
      wanted={json.loads(d)['start']:i for i,d in enumerate(docs)}
      for name,obs,b,h in archive(arch):
       if name not in wanted:continue
       i=wanted[name];a=ls[i][obs]
       result=diff(a,b,obs);counts[result]+=1
       if not result.startswith('agree'):mistakes.append([i+args.first,obs,result,sha(json.dumps(a,sort_keys=True).encode()),h])
    else:
      m=subprocess.run(['node',args.model,str(chunk)],capture_output=True,timeout=60,preexec_fn=child_limit)
      if m.returncode!=0:
       print('model nonzero',m.returncode,sha(m.stdout),sha(m.stderr));return 1
      ms=list(map(json.loads,m.stdout.splitlines()));assert len(ms)==n
      prior={}
      if args.panel=='fresh':
       for p in sorted(args.prior.glob('fresh-digests-*.tsv')):
        for e in csv.DictReader(p.open(),fieldnames=['id','observer','bytes','lines','sha256','start_sha256'],delimiter='\t'):
         if e['id']=='id':continue
         prior[(int(e['id']),e['observer'])]=e
      for j,(doc,aa,mm) in enumerate(zip(docs,ls,ms)):
       i=j+args.first
       assert mm['start_sha256']==sha(doc)
       for obs in OBS:
        b=mm[obs]['projection'];a=aa[obs];q=mm[obs]
        if args.panel=='fresh':
         e=prior[(i,obs)]
         if e['start_sha256']!=sha(doc) or q['sha256']!=e['sha256'] or q['bytes']!=int(e['bytes']) or q['lines']!=int(e['lines']):
          counts['prior-digest-mismatch']+=1
        else:
         data=doc+b'\n';d=json.loads(doc);key=d['batch']+'/'+d['start']
         try:
          status,rc,native_bytes,native_sha=native_digest([args.ref,key,obs,'program-stdin',str(len(data))],data)
          if status:counts['native-'+status]+=1
          elif rc!=0 and not(rc==2 and q['status']=='refused' and not native_bytes):counts['native-incomplete']+=1
          elif native_sha!=q['sha256']:counts['native-digest-mismatch']+=1
          else:counts['native-record-exact']+=1
         except subprocess.TimeoutExpired:counts['native-timeout']+=1
        result=diff(a,b,obs);counts[result]+=1
        if not result.startswith('agree'):mistakes.append([i,obs,result,sha(json.dumps(a,sort_keys=True).encode()),sha(json.dumps(b,sort_keys=True).encode())])
    print(json.dumps({'panel':args.panel,'first':args.first,'last':args.first+n,'counts':dict(counts),'differences':mistakes},separators=(',',':')))
    return 0
if __name__=='__main__':raise SystemExit(main())
