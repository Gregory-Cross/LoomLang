"""Trusted mathematical E4 start builder and bounded ordinary stream digest collector."""
import argparse, collections, fcntl, hashlib, json, os, pathlib, resource, signal, subprocess, sys, tempfile, threading, time
sys.set_int_max_str_digits(0)
D=pathlib.Path(__file__).resolve().parent
def raw(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):
    if type(v) is int and v>=0:return v
    if type(v) is list:return tuple(canonical(x) for x in v)
    raise ValueError('this bounded mathematical recipe accepts naturals and tuples only')
def start(program,data,W,C):
    text=(D/f'program-{program}.json').read_bytes()
    t=json.loads(text); pool=t['pool'].copy()
    def decode(k):
        v=pool[k]
        if type(v) is int:return v
        if v[0]=='tuple':return tuple(map(decode,v[1]))
        if v[0]=='case':return ('case',v[1],v[3],decode(v[4]))
        raise ValueError('unknown bound pool entry')
    by={decode(k):k for k in pool}
    assert len(by)==len(pool),'duplicate catalogue content'
    def install(v):
        if v in by:return by[v]
        node=v if type(v) is int else ['tuple',[install(x) for x in v]]
        k='measure_input_'+str(len(pool));assert k not in pool
        pool[k]=node;by[v]=k
        return k
    key=install(canonical(data))
    identity=sha(raw([t,data,W,C]))
    doc={'batch':'card0623','start':identity,
         'context':{'admission':'shelf','admission_map':'shelf-map','build':'shelf-build',
                    'descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},
                    'export':'b','program':identity,'schedule':'no-external-interruption','scope':'serial-root'},
         'pool':pool,'admissions':{'input':key},'offered':['input'],'grant':{'W':W,'C':C},
         'declarations':t['declarations'],'program':t['program'],
         'selection':[t['program']['entry'],'entry',1],'builtin_pool':t['builtin_pool']}
    return raw(doc)
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(startfile,exe,lock):
    rb=pathlib.Path(startfile).read_bytes();d=json.loads(rb)
    xsha=sha(pathlib.Path(exe).read_bytes())
    assert xsha==(D/'EVALUATOR-SHA.txt').read_text().strip()
    digest=hashlib.sha256();lines=total=partial=read_total=0;paid=None;end=None;reason=None
    with open(lock,'a+b') as f,tempfile.TemporaryFile() as inputfile,tempfile.TemporaryFile() as err:
        def no_slot(*args):raise TimeoutError('exclusive shared slot acquisition timeout')
        signal.signal(signal.SIGALRM,no_slot);signal.alarm(180)
        try:fcntl.flock(f,fcntl.LOCK_EX)
        finally:signal.alarm(0)
        inputfile.write(rb);inputfile.seek(0)
        p=subprocess.Popen([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(rb))],stdin=inputfile,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
        clock=time.monotonic(); expired=[]
        def kill():
            expired.append('timeout')
            try:p.kill()
            except ProcessLookupError:pass
        timer=threading.Timer(60,kill);timer.start()
        def terminate():
            try:p.kill()
            except ProcessLookupError:pass
        try:
            while True:
                line=p.stdout.readline((8<<20)+1)
                if not line:break
                read_total+=len(line)
                if len(line)>8<<20:
                    reason='line cap';partial=len(line);terminate();break
                if total+len(line)>512<<20:
                    reason='stream cap';partial=len(line);terminate();break
                if not line.endswith(b'\n'):
                    reason='incomplete line';partial=len(line);terminate();break
                digest.update(line);total+=len(line);lines+=1
                try:q=json.loads(line)
                except ValueError:
                    reason='invalid record';terminate();break
                if 'committed_pair' in q:paid=q['committed_pair']
                if q.get('kind')=='public-projection':
                    v=q['projection']
                    end={'result':v['result']} if 'result' in v else {'stop':True} if 'stop' in v else {'failure':True} if 'failure' in v else {'unrecognized_projection':True}
            rc=p.wait(timeout=5)
        finally:
            timer.cancel()
            if p.poll() is None:terminate();p.wait()
            p.stdout.close()
        err.seek(0); eh=hashlib.sha256();eb=0
        while block:=err.read(65536):eh.update(block);eb+=len(block)
        elapsed=time.monotonic()-clock
    reason=reason or (expired[0] if expired else None)
    # Prefix debits are not the price of a completed answer.
    complete=reason is None and rc==0 and end is not None
    return {'start_sha256':sha(rb),'grant':d['grant'],'complete':complete,'exit':rc,'limit':reason,'ending':end if complete else None,
            'paid':paid if complete else None,'prefix_paid':paid if not complete else None,
            'record_sha256':digest.hexdigest(),'record_digest_scope':'full' if complete else 'complete-line prefix',
            'bytes':total,'lines':lines,'read_bytes':read_total,'excluded_final_bytes':partial,
            'stderr_sha256':eh.hexdigest(),'stderr_bytes':eb,'seconds':round(elapsed,6)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='mode',required=True)
    s=sub.add_parser('start');s.add_argument('program',type=int,choices=[18,19]);s.add_argument('data',help='JSON mathematical data');s.add_argument('W',type=int);s.add_argument('C',type=int);s.add_argument('output',type=pathlib.Path)
    r=sub.add_parser('run');r.add_argument('startfile',type=pathlib.Path);r.add_argument('--exe',type=pathlib.Path,required=True);r.add_argument('--lock',type=pathlib.Path,required=True)
    a=p.parse_args()
    if a.mode=='start':
        if min(a.W,a.C)<0:raise ValueError('natural grant expected')
        a.output.write_bytes(start(a.program,json.loads(a.data),a.W,a.C))
    else:print(json.dumps(run(a.startfile,a.exe,a.lock),ensure_ascii=False))
if __name__=='__main__':main()
