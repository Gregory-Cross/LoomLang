"""Bounded Linux reference runner; preserves actual outcomes and both paid axes."""
from library import *
import argparse,fcntl,hashlib,json,resource,subprocess,tempfile,time
from pathlib import Path
CAP=128*1024*1024;MEM=1024*1024*1024
ELF='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def sha(x):return hashlib.sha256(x).hexdigest()
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def read(f,parse=False):
    f.seek(0);hh=hashlib.sha256();bytes_=0;paid=[0,0];cum=[0,0];E=0;rows=0;projections=[];pre=0;bad=None
    for ln in f:
        bytes_+=len(ln);hh.update(ln)
        if parse and bad is None:
            try:
                o=json.loads(ln)
                if o['kind']=='private-event':
                    rows+=1
                    for i,v in enumerate(o['event_debit']):paid[i]+=v
                    E+=o['committed_prefix_after']-o['committed_prefix_before'];cum=o['committed_pair']
                elif o['kind']=='public-projection':projections.append(o['projection'])
                elif o['kind']=='pre-entry':pre+=1
            except (ValueError,KeyError,TypeError) as e:bad=type(e).__name__
    out=dict(bytes=bytes_,sha256=hh.hexdigest())
    if parse:out.update(paid=paid,cumulative=cum,E=E,rows=rows,projections=projections,pre=pre,parse_error=bad)
    return out
def capture(exe,doc,r):
    obs=r.get('observer','ordinary');grant=r.get('grant',[r['W'],r['C']] if 'W' in r else None)
    raw=encode(make_start(doc,r['op'],unpack(r['payload']),*grant,r['key']))
    assert len(raw)==r['bytes'] and sha(raw)==r['sha256'],r['key']
    start=time.monotonic();code=None;fault=None
    with tempfile.TemporaryFile(dir=D) as o,tempfile.TemporaryFile(dir=D) as e:
        try:
            p=subprocess.run([str(exe),'DOT0310/'+r['key'],obs,'program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=40,preexec_fn=limits,check=False)
            code=p.returncode
        except subprocess.TimeoutExpired:fault='timeout'
        except OSError as e1:fault='launch-'+str(e1.errno)
        out=read(o,True);err=read(e)
        if out['bytes']>CAP or err['bytes']>CAP:fault='stream-cap'
        if code is not None and code<0 and fault is None:fault='signal-'+str(-code)
        if code==4 and fault is None:fault='storage-exhaustion'
        pp=out.pop('projections');p=pp[0] if len(pp)==1 else None
        if fault:outcome='incomplete';value=None
        elif code!=0:outcome='tool-error' if code==2 else 'unexpected-exit';value=None
        elif out['parse_error'] or out['pre'] or p is None:outcome='bad-capture';value=None
        elif 'result' in p:outcome='return';value=p['result']
        elif 'stop' in p:outcome={'W':'work','C':'construction'}.get(p['stop'].get('axis','host'),p['stop'].get('axis','host'));value=None
        elif 'failure' in p:outcome='failure';value=None
        else:outcome='unknown';value=None
        expected=r.get('outcome','return');exp_paid=r.get('paid',[r['W'],r['C']] if 'W' in r else None)
        good=outcome==expected and code==0 and fault is None and out['parse_error'] is None and out['pre']==0 and len(pp)==1 and err['bytes']==0 and out['paid']==out['cumulative']==exp_paid and out['E']==r['E']
        if expected=='return':good=good and value==r['shown']
        linked=[p.get('selected_debit'),p.get('available')] if p and obs=='linked-exact' else None
        if obs=='linked-exact':good=good and linked==r['linked']
        result=dict(key=r['key'],cohort=r['cohort'],op=r['op'],observer=obs,doc_sha256=r['sha256'],outcome=outcome,result=value,exit=code,incomplete=fault,stdout=out,stderr=err,linked=linked,projection_count=len(pp),wall_s=round(time.monotonic()-start,4),passed=good)
        if not good:
            e.seek(0);result['diagnostic']=e.read(2000).decode('utf8','replace')
        if r['key']=='0001-add' or (not good and not fault):
            o.seek(0);b=o.read(100000)
            (D/f'CAPTURE-{r["key"]}-{obs}.txt').write_text(b.decode('utf8','replace'))
        return result
def main():
    ap=argparse.ArgumentParser();ap.add_argument('exe',type=Path);ap.add_argument('lock');ap.add_argument('--smoke',action='store_true');a=ap.parse_args()
    exe=a.exe.resolve();assert sha(exe.read_bytes())==ELF
    for line in (D/'NATIVE-FREEZE.sha256').read_text().splitlines():
        h,p=line.split(maxsplit=1);assert sha((D/p).read_bytes())==h,p
    doc=json.loads((D/'PROGRAM.json').read_bytes())
    rows=[json.loads(x) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for x in p.read_text().splitlines()]
    rows += [json.loads(x) for x in (D/'CONTROL-PREDICTIONS.jsonl').read_text().splitlines()]
    assert len(rows)<=700
    if a.smoke:rows=[rows[0],next(r for r in rows if r['op']=='read' and r['cohort']=='bad-input' and r['payload'][1][0:2]==['case','zsign'])]
    prefix='SMOKE' if a.smoke else 'NATIVE'
    done=set();stopped={}
    for f in sorted(D.glob(prefix+'-RUNS-*.jsonl')):
        for l in f.read_text().splitlines():
            r=json.loads(l);key=(r['key'],r['observer']);assert key not in done;done.add(key)
            if r['cohort']=='harmonic' and r.get('incomplete') and r['incomplete'] in ('stream-cap','timeout','storage-exhaustion','signal-25','signal-9','signal-11'):
                stopped[r['op']]=r['key']
    rows=[r for r in rows if (r['key'],r.get('observer','ordinary')) not in done]
    print('elf',ELF,'prior',len(done),'pending',len(rows),flush=True)
    total=good=skip=batch=0;idx=len(list(D.glob(prefix+'-RUNS-*.jsonl')))
    while rows:
        before=time.monotonic()
        with open(a.lock,'a+b') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX);wait=time.monotonic()-before;batch+=1;n=0;beg=time.monotonic()
            while rows and n<200 and (n==0 or time.monotonic()-beg<5):
                r=rows.pop(0);n+=1;total+=1
                if r['cohort']=='harmonic' and r['op'] in stopped:
                    res=dict(key=r['key'],cohort=r['cohort'],op=r['op'],observer='ordinary',outcome='NOT RUN-resource-frontier',earlier=stopped[r['op']],passed=False);skip+=1
                else:
                    res=capture(exe,doc,r);good+=int(res['passed'])
                    if r['cohort']=='harmonic' and res['incomplete'] in ('stream-cap','timeout','storage-exhaustion','signal-25','signal-9','signal-11'):
                        stopped[r['op']]=r['key']
                if (total-1)%150==0:idx+=1
                with (D/f'{prefix}-RUNS-{idx:02}.jsonl').open('a') as f:f.write(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
                if not res['passed']:print('nonpass',r['key'],res['outcome'],res.get('incomplete'),res.get('diagnostic'),flush=True)
        print('batch',batch,'wait',round(wait,3),'duration',round(time.monotonic()-beg,3),'n',n,'done',total,'pass',good,'skip',skip,flush=True)
    print('FINISHED',total,'pass',good,'skip',skip,'prior',len(done),flush=True)
if __name__=='__main__':main()
