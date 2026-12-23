from native import *
import signal
PEER=(D.parent/'inputs/cloud-deliveries/2026-12-22-last-review-of-multiplication/evaluator/e4.mjs').resolve()
LOCK=Path(os.environ['LOOM_LOCK'])
# deterministic one-to-one binding to frozen original model inputs.
def allrows():
    for r in rows('panel-*.jsonl')+rows('curves-*.jsonl'):
        a=r['new']
        yield dict(kind=r['kind'],key=r['key'],arm='new',cohort=r['cohort'],payload=r['payload'],**{k:a[k] for k in ('price','answer','sha256','bytes') if k in a})
    for r in rows('gcd-[0-9]*.jsonl'):
        yield dict(kind='gcd',key=r['key'],arm='new',cohort='gcd',payload=r['payload'],price=r['price'],answer=r['expected'],sha256=r['sha256'],bytes=r['bytes'])
def id(r):return r['kind'],r['key']
def getplan():
    skip={id(r) for r in rows('NATIVE-PLAN.jsonl') if r['arm']=='new'}
    out=[r for r in allrows() if id(r) not in skip]
    assert len(set(map(id,out)))==len(out)
    return out
def raw(r):
    if r['payload'][0]=='dense-ones':
        n=r['payload'][1];p=spay([[1]*n for _ in range(n)],[n]*n,n,['solution',1,[1]*n])
    else:p=unpack(r['payload'])
    d=modeldoc(r['kind'],'new');key=r['kind']+'-'+r['key'] if r['kind']!='gcd' else r['key']
    b=enc(start(d,p,*r['price'][:2],key,'a4-pair'));assert sha(b)==r['sha256'] and len(b)==r['bytes'];return b
def fail(r,outcome,fault=None,**extra):
    return dict(kind=r['kind'],key=r['key'],arm='new',expected=r.get('answer'),price=r.get('price'),doc_sha=r.get('sha256'),passed=False,outcome=outcome,incomplete=fault,**extra)
def handler(a,b):raise TimeoutError('frame-timeout')
class Worker:
    def __init__(self):
        self.err=tempfile.TemporaryFile(dir=D);self.p=subprocess.Popen(['node','--jitless','--max-old-space-size=128',str(PEER),'--serve'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.err,preexec_fn=limits)
        self.buf=b''
    def get(self,n):
        while len(self.buf)<n:
            z=os.read(self.p.stdout.fileno(),65536)
            if not z:raise EOFError('peer EOF')
            self.buf+=z
        z,self.buf=self.buf[:n],self.buf[n:];return z
    def line(self):
        while b'\n' not in self.buf:
            b=os.read(self.p.stdout.fileno(),65536)
            if not b:raise EOFError('peer EOF before header')
            self.buf+=b
            if len(self.buf)>CAP:raise RuntimeError('header-cap')
        r,self.buf=self.buf.split(b'\n',1);return r
    def close(self,kill=False):
        if self.p.poll() is None:
            if kill:self.p.kill()
            else:
                try:self.p.stdin.close();self.p.wait(timeout=2)
                except (BrokenPipeError,subprocess.TimeoutExpired):self.p.kill()
        code=self.p.wait();self.err.seek(0);v=self.err.read(2000);self.err.close()
        diag=v.decode('utf8','replace').replace(str(PEER),PEER.name).replace(str(D),'[packet]')
        return code,diag
    def one(self,r):
        signal.alarm(40);t=time.monotonic()
        try:
            b=raw(r);self.p.stdin.write(b'ordinary\t'+b);self.p.stdin.flush()
            header=self.line().decode('utf8','replace');parts=header.split(' ',2);code,size=int(parts[0]),int(parts[1]);why=parts[2] if len(parts)>2 else ''
            if size>CAP:raise RuntimeError('stream-cap-announced:'+str(size))
            hh=hashlib.sha256();W=C=E=pre=0;P=[];cum=None;err=None;partial=b'';remain=size
            while remain:
                c=self.get(min(remain,65536));remain-=len(c);hh.update(c);partial+=c;ls=partial.split(b'\n');partial=ls.pop()
                if code==0:
                    for l in ls:
                        if err:continue
                        try:
                            a=json.loads(l)
                            if a['kind']=='private-event':
                                x,y=a['event_debit'];W+=x;C+=y;E+=a['committed_prefix_after']-a['committed_prefix_before'];cum=a['committed_pair']
                            elif a['kind']=='public-projection':P.append(a['projection'])
                            elif a['kind']=='pre-entry':pre+=1
                        except (ValueError,KeyError,TypeError) as ex:err=type(ex).__name__
            value=P[0].get('result') if len(P)==1 else None
            good=code==0 and err is None and not partial and pre==0 and len(P)==1 and value==r['answer'] and [W,C,E]==r['price'] and cum==r['price'][:2]
            return dict(kind=r['kind'],key=r['key'],arm='new',expected=r['answer'],price=r['price'],doc_sha=r['sha256'],passed=good,outcome='return' if good else 'nonpass',exit=code,why=why,stdout_bytes=size,stdout_sha256=hh.hexdigest(),actual_paid=[W,C,E],cumulative=cum,result=value,pre_entry=pre,parse_error=err,wall_s=round(time.monotonic()-t,5)),False
        except (TimeoutError,EOFError,BrokenPipeError,RuntimeError,OSError) as e:
            code,diag=self.close(kill=True);return fail(r,'incomplete',type(e).__name__+':'+str(e),exit=code,diagnostic=diag,wall_s=round(time.monotonic()-t,5)),True
        finally:signal.alarm(0)
def main():
    assert sha(PEER.read_bytes())==PEER_SHA
    signal.signal(signal.SIGALRM,handler)
    todo=getplan();done={(r['kind'],r['key']) for r in rows('CONTINUATION-RUNS-*.jsonl')};assert len(done)<=len(todo)
    active=0;i=len(done);todo=[r for r in todo if id(r) not in done]
    def save(r):
        nonlocal i
        with (D/f'CONTINUATION-RUNS-{i//75:03}.jsonl').open('a') as f:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
        i+=1
        if not r['passed'] and not r['outcome'].startswith('NOT RUN'):print('nonpass',id(r),r['outcome'],r.get('incomplete'),flush=True)
    while todo:
        with open(LOCK,'a+b') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX);beg=time.monotonic();w=None;n=0
            while todo and n<50 and (n==0 or time.monotonic()-beg<5):
                r=todo.pop(0);n+=1
                if active+time.monotonic()-beg>=360:save(fail(r,'NOT RUN-budget'));continue
                if 'price' not in r:save(fail(r,'NOT RUN-model-cap'));continue
                if r['price'][2]>20000 or r['bytes']>1048576:save(fail(r,'NOT RUN-frontier'));continue
                if w is None:w=Worker()
                q,broke=w.one(r);save(q)
                if broke:w=None
            if w is not None:
                code,diag=w.close()
                if code!=0:print('batch close fatal',code,diag,flush=True)
            active+=time.monotonic()-beg
        print('continuation',i,'pending',len(todo),'active_s',round(active,3),flush=True)
    print('FINISHED continuation',i,'active_s',round(active,3),flush=True)
if __name__=='__main__':main()
