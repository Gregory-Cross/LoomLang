"""Run a trusted benign bound shelf input under the exact local evaluator.
Stream records, retain only aggregate public ending/paid and byte digest.
"""
import argparse,fcntl,hashlib,json,os,resource,runpy,signal,subprocess,sys,tempfile,threading,time
from pathlib import Path
root=Path(__file__).resolve().parent.parent
def sha(b): return hashlib.sha256(b).hexdigest()
def cap():
    resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(k,path,edition,exe,lock,override=None):
    shelf=root/'inputs/examples';expected=json.loads((root/'public-inputs.json').read_text())
    manifest={x['path']:x['sha256'] for x in expected['files']}
    def read(p):
        q=(root/'inputs'/p);b=q.read_bytes()
        if sha(b)!=manifest[p]:raise ValueError('bound source mismatch '+p)
        return b
    read('examples/run.py');mod=runpy.run_path(str(shelf/'run.py'))
    row=json.loads(read('examples/catalogue.json'))[k-1]
    p=f"examples/{row['name']}/program.json"
    if k==8 and edition=='E4-joined':
        patch=read('cloud-deliveries/2026-12-24-proofs-joined/e4/01-program-08.patch').decode()
        chunk=next(s for s in patch.split('diff --git ')[1:] if s.startswith('a/reference/lean/E4-shelf/data/08-prime-proof-tree.json '))
        b=('\n'.join(s[1:] for s in chunk.splitlines() if s.startswith('+') and not s.startswith('+++'))+'\n').encode()
        if b!=(Path(__file__).parent/'P08-joined.json').read_bytes():raise ValueError('joined graph mismatch')
    else:b=read(p)
    program=json.loads(b); grantdoc=json.loads(Path(path).read_bytes())
    if override is not None:grantdoc['grant']={'W':override[0],'C':override[1]}
    doc,raw,claim=mod['make_start'](program,row['kind'],grantdoc)
    doc['context']['descriptors']['profile']='a4-pair' if edition.startswith('E4') else 'a3b-pair'
    raw=mod['raw'](doc)
    ebytes=Path(exe).read_bytes()
    expect=(Path(__file__).parent/'EVALUATOR-SHA.txt').read_text().split()[0]
    if sha(ebytes)!=expect:raise ValueError('reference executable mismatch')
    with open(lock,'a+b') as f, tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as stderr:
        def deadline(*a):raise TimeoutError('slot acquisition timeout')
        signal.signal(signal.SIGALRM,deadline);signal.alarm(180)
        try:fcntl.flock(f,fcntl.LOCK_EX)
        finally:signal.alarm(0)
        inp.write(raw);inp.seek(0)
        start=time.monotonic()
        proc=subprocess.Popen([str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=stderr,preexec_fn=cap)
        expired=[]
        def kill():
            expired.append('timeout')
            try:proc.kill()
            except ProcessLookupError:pass
        timer=threading.Timer(60,kill);timer.start();total=lines=0;digest=hashlib.sha256();paid=[0,0];end=None;reason=None
        try:
            while True:
                line=proc.stdout.readline((8<<20)+1)
                if not line:break
                if len(line)>8<<20:
                    reason='line cap';proc.kill();break
                total+=len(line)
                if total>512<<20:
                    reason='stream cap';proc.kill();break
                digest.update(line);lines+=1
                try:q=json.loads(line)
                except ValueError:
                    reason='invalid/incomplete record';proc.kill();break
                if 'committed_pair' in q:paid=q['committed_pair']
                if q.get('kind')=='public-projection':
                    v=q['projection'];end={k:v[k] for k in ('result',) if k in v}
                    if 'stop' in v:end={'stop':True}
                    if 'failure' in v:end={'failure':True}
            rc=proc.wait(timeout=5)
        finally:
            timer.cancel()
            if proc.poll() is None:proc.kill();proc.wait()
            proc.stdout.close()
        reason=reason or (expired[0] if expired else None)
        return dict(program=k,edition=edition,input_sha256=sha(Path(path).read_bytes()),start_sha256=sha(raw),graph_sha256=sha(b),grant=doc['grant'],paid=paid,ending=end,record_sha256=digest.hexdigest(),bytes=total,lines=lines,returncode=rc,limit=reason,complete=rc==0 and reason is None and end is not None,seconds=round(time.monotonic()-start,6))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('program',type=int);p.add_argument('input',type=Path);p.add_argument('--edition',default='E4',choices=['E3','E4','E4-joined'])
    p.add_argument('--exe',type=Path,required=True);p.add_argument('--lock',type=Path,required=True)
    a=p.parse_args();print(json.dumps(run(a.program,a.input,a.edition,a.exe,a.lock),ensure_ascii=False))
if __name__=='__main__':main()
