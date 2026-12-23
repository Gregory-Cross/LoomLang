"""Serial Linux evaluator driver. Complete records streamed to a digest, not stored.
Runtime disallows parallel evaluator runs through the shared flock, and checks
that the projection and final committed prefix agree with normal-return status.
"""
import argparse,fcntl,hashlib,json,pathlib,subprocess,tempfile,time,sys,os,itertools,signal,resource,contextlib
from generate import document,matrix,controls,compact
from independent import extra
from model import model

def run(exe,lock,doc,observer='ordinary',timeout=30,already_locked=False):
    data=(compact(doc)+'\n').encode()
    a=time.monotonic()
    with (contextlib.nullcontext() if already_locked else open(lock,'a')) as l:
        if l is not None:fcntl.flock(l,fcntl.LOCK_EX)
        start=time.monotonic()
        with tempfile.TemporaryFile() as err:
            max_stdout=2*1024**3;max_line=16*1024**2
            capped=False
            def limit_stderr():resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
            command=['timeout','--kill-after=2',str(timeout),str(exe),doc['batch']+'/'+doc['start'],observer,'program-stdin',str(len(data))]
            h=hashlib.sha256(); n=0; lines=0; rawlast=b''; privlast=b''; projections=0; final_lf=False
            try:
                p=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,start_new_session=True,preexec_fn=limit_stderr)
                try:p.stdin.write(data);p.stdin.close()
                except BrokenPipeError:pass
                pending=b''
                while True:
                    chunk=p.stdout.read(65536)
                    if not chunk:break
                    h.update(chunk);n+=len(chunk)
                    if n>max_stdout:
                        capped=True;break
                    pieces=(pending+chunk).split(b'\n');pending=pieces.pop()
                    if len(pending)>max_line:
                        capped=True;break
                    for item in pieces:
                        line=item+b'\n'
                        if len(line)>max_line:
                            capped=True;break
                        lines+=1;rawlast=line;final_lf=True
                        if b'"kind":"private-event"' in line:privlast=line
                        if b'"kind":"public-projection"' in line:projections+=1
                    if capped:break
                if pending:final_lf=False
                if capped:
                    try:os.killpg(p.pid,signal.SIGTERM)
                    except ProcessLookupError:pass
                    try:p.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        try:os.killpg(p.pid,signal.SIGKILL)
                        except ProcessLookupError:pass
                p.stdout.close()
                rc=p.wait()
                err.seek(0);stderr=err.read(4096).decode(errors='replace')
            except OSError as e:
                return {'id':doc['start'],'observer':observer,'status':'NOT RUN','error':str(e)}
        elapsed=time.monotonic()-start
    row={'id':doc['start'],'observer':observer,'input_sha256':hashlib.sha256(data).hexdigest(),'exit':rc,'seconds':round(elapsed,4),
         'bytes':n,'lines':lines,'stream_sha256':h.hexdigest(),'final_lf':final_lf,'projections':projections,'status':'INCOMPLETE'}
    if stderr:row['stderr']=stderr[:512]
    if rc in (124,137) or capped:row['status']='CAPPED'
    if capped:row['cap']='stdout 2 GiB or line 16 MiB'
    if not capped and rc==0 and final_lf and rawlast:
        try:
            last=json.loads(rawlast)
            if last.get('kind')=='public-projection' and projections==1:
                proj=last['projection']
                if 'result' in proj and type(proj['result']) is int:
                    row['result']=proj['result'];row['status']='RETURN'
                elif 'stop' in proj:row['stop']=proj['stop'];row['status']='STOP'
                else:row['projection']=proj;row['status']='OTHER'
                if observer=='linked-exact':
                    row['selected_debit']=proj.get('selected_debit')
                    row['available']=proj.get('available')
            elif last.get('kind')=='pre-entry':
                row['report']=last.get('report');row['status']='PRE-ENTRY'
        except Exception as e:row['parse_error']=str(e)
    if privlast:
        try:
            p=json.loads(privlast)
            row['paid_pair']=p['committed_pair'];row['paid']=p['committed_prefix_after']
        except Exception as e:row['private_error']=str(e)
    return row

def jobs(which):
    if which=='baseline':
        yield document(matrix()),'ordinary'
        yield document(matrix()),'linked-exact'
        for name,g in extra():
            if name.startswith('switch') or name in ('renamed-positive','lone-red','lone-blue'):yield document(g,name),'ordinary'
        return
    # Native full panel after baseline. Round-robin family order so early caps do
    # not spend all time on one family. This order is generated without labels.
    groups=[[],[],[],[],[]]
    for name,g in controls():
        index=0 if name.startswith('cell-') else 1 if name.startswith('badbit-') else 2 if name.startswith('pair-') else 3 if name.startswith('plant-') else 4
        groups[index].append((name,g))
    for group in itertools.zip_longest(*groups):
        for item in group:
            if item:yield document(item[1],item[0]),'ordinary'

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--exe',required=True,type=pathlib.Path);ap.add_argument('--lock',required=True)
    ap.add_argument('--out',required=True,type=pathlib.Path)
    ap.add_argument('--which',choices=['baseline','controls'],required=True)
    ap.add_argument('--budget',type=int,default=900);ap.add_argument('--timeout',type=int,default=30)
    args=ap.parse_args()
    active=0.0;seen=set();results=[]
    args.out.mkdir(exist_ok=True,parents=True)
    # Resume only a previously completed logged run; preserve failures as attempts.
    for p in args.out.glob(args.which+'-*.jsonl'):
        for line in p.read_text().splitlines():
            row=json.loads(line);seen.add((row['id'],row['observer']));active+=row.get('seconds',0.0)
    batch_lock=None;batch_n=0;batch_started=0.0
    try:
        for d,observer in jobs(args.which):
            if (d['start'],observer) in seen:continue
            if active>=args.budget:break
            grouped=args.which=='controls'
            if grouped and batch_lock is None:
                batch_lock=open(args.lock,'a');fcntl.flock(batch_lock,fcntl.LOCK_EX)
                batch_n=0;batch_started=time.monotonic()
            row=run(args.exe.resolve(),args.lock,d,observer,args.timeout,already_locked=grouped)
            row['expected']=int(d['start'] in ('baseline','renamed-positive'))
            row['match']=row.get('status')=='RETURN' and row.get('result')==row['expected']
            if args.which=='baseline':
                m=model(d);row['model_equal']=row.get('paid')==m['paid'] and row.get('paid_pair')==[m['W'],m['C']] and row.get('result')==m['answer']
            part=len(seen)//400
            with (args.out/f'{args.which}-{part:03}.jsonl').open('a') as f:f.write(json.dumps(row,separators=(',',':'))+'\n')
            seen.add((d['start'],observer));results.append(row);batch_n+=1;active+=row.get('seconds',0.0)
            if len(results)==1 or len(results)%25==0 or not row['match']:print(json.dumps({k:row.get(k) for k in ('id','status','result','match','seconds','paid','paid_pair','model_equal')}),flush=True)
            # Keep one native invocation active at a time. Release the lock
            # after at most 200 small invocations or 5 elapsed batch seconds;
            # a slow invocation is always followed by an immediate release.
            if batch_lock is not None and (batch_n>=200 or time.monotonic()-batch_started>=5):
                batch_lock.close();batch_lock=None
    finally:
        if batch_lock is not None:batch_lock.close()
    print('NEW RUNS',len(results),'MATCHES',sum(x['match'] for x in results),'SEEN',len(seen),'CUMULATIVE_ACTIVE_SECONDS',round(active,3),flush=True)
if __name__=='__main__':main()
