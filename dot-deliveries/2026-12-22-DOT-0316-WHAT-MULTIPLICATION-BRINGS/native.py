"""Actual bounded old reference and E4 draft-peer replay; no draft script changes."""
from study import *
import argparse,resource,tempfile,subprocess,time,fcntl,os
MEM=1024*1024*1024;CAP=128*1024*1024
PEER_SHA='48ac1bf19d14dad53e8ed7204c6cb4ecbb1e325d5e68523e01fff0a5869c409b'
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def rows(pat):
 return [json.loads(l) for p in sorted(D.glob(pat)) for l in p.read_text().splitlines()]
def modeldoc(kind,arm):return load(D/f'{kind}-{arm}-program.json') if kind!='gcd' else load(D/'gcd-program.json')
def prepare():
    out=[];counts=Counter()
    for r in rows('panel-*.jsonl'):
        key=(r['kind'],r['cohort'])
        if counts[key]>=2:continue
        counts[key]+=1;out.append(r)
    for r in rows('curves-*.jsonl'):
        if r['key'] in ('mul-0-8','mul-0-133','mul-1-133','div-3-8','div-4-8','fraction-mul-8','fraction-mul-133','dense-6','square-4'):out.append(r)
    for r in rows('gcd-[0-9]*.jsonl'):
        if r['width'] not in (1,8):continue
        out.append(dict(kind='gcd',key=r['key'],payload=r['payload'],expected=r['expected'],cohort='gcd',new=dict(price=r['price'],answer=r['expected'],sha256=r['sha256'],bytes=r['bytes'],match=r['match'])))
    # Five independently hand-priced primitive examples, full entry includes one input, two literal reads.
    for op,x,y in [('mul',3,5),('divmod',7,0),('divmod',3,16),('divmod',13,3),('shl',3,2)]:
        doc={'program':{'entry':'main','definitions':{'main':{'parameters':['arg'],'root':'s0','sites':{'s0':['prim',op,['s1','s2']],'s1':['literal','x'],'s2':['literal','y']}}}},'declarations':[],'pool':{'zero':0,'x':x,'y':y},'builtin_pool':[]}
        if y==0:doc['program']['definitions']['main']['sites']['s2']=['literal','zero'];del doc['pool']['y']
        key='primitive-'+op+'-'+str(x)+'-'+str(y)
        m=Meter(doc);v=m.entry(0);raw=enc(start(doc,0,*m.price()[:2],key,'a4-pair'))
        (D/f'{key}.json').write_bytes(raw)
        out.append(dict(kind='primitive',key=key,payload=pack(0),expected=show(v),cohort='primitive',new=dict(price=m.price(),answer=show(v),sha256=sha(raw),bytes=len(raw),match=True)))
    plan=[]
    for r in out:
        for arm in ('old','new'):
            if arm not in r:continue
            a=r[arm]
            if not a.get('match') and str(a.get('answer'))!=str(r['expected']):
                plan.append(dict(kind=r['kind'],key=r['key'],arm=arm,expected=r['expected'],cohort=r['cohort'],payload=r['payload'],not_run='model-nonpass'));continue
            if 'price' not in a:
                plan.append(dict(kind=r['kind'],key=r['key'],arm=arm,expected=r['expected'],cohort=r['cohort'],payload=r['payload'],not_run='model-incomplete'));continue
            plan.append(dict(kind=r['kind'],key=r['key'],arm=arm,expected=a['answer'],price=a['price'],sha256=a['sha256'],bytes=a['bytes'],cohort=r['cohort'],payload=r['payload']))
    (D/'NATIVE-PLAN.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in plan))
    # Deliver representative complete docs per library, preserving exact frozen grant and bytes.
    for kind in ['integer','fraction','system','polynomial','gcd']:
        for arm in ['old','new']:
            r=next((r for r in plan if r['kind']==kind and r['arm']==arm and 'not_run' not in r),None)
            if r is None:continue
            raw=raw_for(r);(D/f'EXAMPLE-{kind}-{arm}.json').write_bytes(raw)
    print('frozen native plan',len(plan))
def raw_for(r):
    if r['kind']=='primitive':raw=(D/(r['key']+'.json')).read_bytes()
    else:
        d=modeldoc(r['kind'],r['arm']);k=(r['kind']+'-'+r['key']) if r['kind']!='gcd' else r['key']
        raw=enc(start(d,unpack(r['payload']),*r['price'][:2],k,'a3b-pair' if r['arm']=='old' else 'a4-pair'))
    assert len(raw)==r['bytes'] and sha(raw)==r['sha256'],r['key'];return raw
def inspect(f,parse):
    f.seek(0);hh=hashlib.sha256();n=W=C=E=0;P=[];pre=0;err=None;cum=None
    for ln in f:
        hh.update(ln);n+=len(ln)
        if parse and err is None:
            try:
                r=json.loads(ln)
                if r['kind']=='private-event':
                    w,c=r['event_debit'];W+=w;C+=c;E+=r['committed_prefix_after']-r['committed_prefix_before'];cum=r['committed_pair']
                elif r['kind']=='public-projection':P.append(r['projection'])
                elif r['kind']=='pre-entry':pre+=1
            except (KeyError,ValueError,TypeError) as e:err=type(e).__name__
    return dict(bytes=n,sha256=hh.hexdigest(),paid=[W,C,E],cumulative=cum,projections=P,pre=pre,parse_error=err)
def execute(r,peer,old):
    if 'not_run' in r:return {**r,'passed':False,'outcome':'NOT RUN'}
    if r['arm']=='old' and old is None:return {**r,'passed':False,'outcome':'NOT RUN-old-build'}
    raw=raw_for(r)
    args=['node','--jitless','--max-old-space-size=128',str(peer),'ordinary'] if r['arm']=='new' else [str(old),'DOT0316/'+r['kind']+'-'+r['key'],'ordinary','program-stdin',str(len(raw))]
    with tempfile.TemporaryFile(dir=D) as o,tempfile.TemporaryFile(dir=D) as e:
        t=time.monotonic();code=None;fault=None
        try:code=subprocess.run(args,input=raw,stdout=o,stderr=e,timeout=40,preexec_fn=limits).returncode
        except subprocess.TimeoutExpired:fault='timeout'
        except OSError as e0:fault='launch-'+str(e0.errno)
        out=inspect(o,True);err=inspect(e,False)
        if out['bytes']>CAP or err['bytes']>CAP:fault='stream-cap'
        if code is not None and code<0 and fault is None:fault='signal-'+str(-code)
        P=out.pop('projections');p=P[0] if len(P)==1 else {};value=p.get('result')
        good=code==0 and fault is None and out['parse_error'] is None and out['pre']==0 and len(P)==1 and value==r['expected'] and out['paid']==r['price'] and out['cumulative']==r['price'][:2]
        e.seek(0);diag=e.read(1200).decode('utf8','replace')
        # redact scratch location from native Node stack only; raw stderr SHA remains.
        diag=diag.replace(str(peer),peer.name).replace(str(D),'[packet]')
        if r['arm']=='new' and not good and code not in (0,2) and not fault: fault='fatal-exit'
        return dict(kind=r['kind'],key=r['key'],arm=r['arm'],expected=r['expected'],price=r['price'],doc_sha=r['sha256'],result=value,stdout=out,stderr={'bytes':err['bytes'],'sha256':err['sha256']},diagnostic=diag,exit=code,incomplete=fault,outcome='return' if good else ('incomplete' if fault else 'nonpass'),passed=good,wall_s=round(time.monotonic()-t,4))
def main():
    a=argparse.ArgumentParser();a.add_argument('--prepare',action='store_true');a.add_argument('--peer',type=Path);a.add_argument('--old',type=Path);a.add_argument('--lock');a.add_argument('--only',choices=['old','new']);q=a.parse_args()
    if q.prepare:prepare();return
    peer=q.peer.resolve();assert sha(peer.read_bytes())==PEER_SHA
    old=q.old.resolve() if q.old and q.old.exists() else None
    if old:assert sha(old.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
    for l in (D/'NATIVE-FREEZE.sha256').read_text().splitlines():
        hh,p=l.split(maxsplit=1);assert sha((D/p).read_bytes())==hh
    plan=rows('NATIVE-PLAN.jsonl');done={(r['kind'],r['key'],r['arm']) for r in rows('NATIVE-RUNS-*.jsonl')};i=len(done)
    for r in plan:
        if q.only and r['arm']!=q.only:continue
        if (r['kind'],r['key'],r['arm']) in done:continue
        with open(q.lock,'a+b') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX);res=execute(r,peer,old)
        with (D/f'NATIVE-RUNS-{i//75:02}.jsonl').open('a') as f:f.write(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
        i+=1
        print(res['kind'],res['key'],res['arm'],res['outcome'],res.get('incomplete'),flush=True)
if __name__=='__main__':main()
