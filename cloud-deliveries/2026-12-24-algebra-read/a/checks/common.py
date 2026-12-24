"""Set LOOM to a clone with the patches in and LOOM_EV to the built evaluator."""
import json,sys,subprocess,os
sys.path.insert(0,os.environ['LOOM']+'/examples')
import run as R
def z(v): return R.tag('signed',0,v) if v>=0 else R.tag('signed',1,-v)
def value(n,rows,claim,ev):
    rows=tuple(tuple(z(a) for a in r) for r in rows)
    if claim=='solution': e=R.tag('evidence',0,(tuple(z(a) for a in ev[0]),ev[1]))
    else: e=R.tag('evidence',1,tuple(z(a) for a in ev))
    return (n,rows,e)
def start(t,val,W=10**9,C=10**9,profile='a4-pair'):
    pool=t['pool'].copy();counts=dict(t['declarations']);counts.update(option=2,order=3,truth=2)
    def dec(k):
        v=pool[k]
        if type(v) is int:return v
        if v[0]=='tuple':return tuple(map(dec,v[1]))
        return R.tag(v[1],v[3],dec(v[4]))
    by={dec(k):k for k in pool}
    def ins(v):
        if v in by:return by[v]
        if type(v) is int:node=v
        elif len(v)==4 and v[0]=='case':node=['case',v[1],counts[v[1]],v[2],ins(v[3])]
        else:node=['tuple',[ins(a) for a in v]]
        k='i%d'%len(pool);pool[k]=node;by[v]=k;return k
    root=ins(val);e=t['program']['entry']
    return {'batch':'t','start':'s','context':{'admission':'a','admission_map':'m','build':'b','descriptors':{'canonical':'K0','hash':'H0','profile':profile},'export':'b','program':'p','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':W,'C':C},'declarations':t['declarations'],'program':t['program'],'selection':[e,'entry',1],'builtin_pool':t['builtin_pool']}
EV=os.environ['LOOM_EV']
def run(doc,timeout=60):
    """end, paid, lines, bytes, seconds: the record is read as a stream."""
    import time
    b=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode();t=time.time()
    p=subprocess.Popen(['timeout',str(timeout),EV,'t/s','ordinary','program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    import threading
    def feed():
        try:p.stdin.write(b);p.stdin.close()
        except BrokenPipeError:pass
    threading.Thread(target=feed).start()
    n=size=0;last=prev=None
    for l in p.stdout: n+=1;size+=len(l);prev,last=last,l
    err=p.stderr.read();p.wait()
    if last is None or p.returncode: return ('exit %s %s'%(p.returncode,err[:200]),None,n,size,time.time()-t)
    d=json.loads(last)
    if d.get('kind')!='public-projection':return (d,None,n,size,time.time()-t)
    end={k:d['projection'][k] for k in ('result','stop','failure') if k in d['projection']}
    q=json.loads(prev)
    return (end.get('result',end),q.get('committed_pair'),n,size,time.time()-t)
