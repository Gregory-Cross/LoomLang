"""Native reference purchase runner. No build/installation performed here."""
from contextlib import nullcontext
import argparse,fcntl,hashlib,json,resource,subprocess,tempfile,time
from pathlib import Path
from library import encode,make_start
D=Path(__file__).resolve().parent
LIMIT=64*1024*1024
MEM=1024*1024*1024
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM))
    resource.setrlimit(resource.RLIMIT_FSIZE,(LIMIT+1,LIMIT+1))
def sha(b):return hashlib.sha256(b).hexdigest()
def readlines(f,parse=False):
    f.seek(0);h=hashlib.sha256();n=0;count=0;paid=[0,0];E=0;events=0;curr=[0,0];projection=[];pre=0;bad=None
    for line in f:
        n+=len(line);h.update(line);count+=1
        if parse and bad is None:
            try:
                obj=json.loads(line)
                if obj['kind']=='private-event':
                    debit=obj['event_debit']
                    for i in (0,1):paid[i]+=debit[i]
                    E+=obj['committed_prefix_after']-obj['committed_prefix_before']
                    events+=1;curr=obj['committed_pair']
                elif obj['kind']=='public-projection':projection.append(obj['projection'])
                elif obj['kind']=='pre-entry':pre+=1
            except (ValueError,KeyError,TypeError,IndexError) as exc:bad=type(exc).__name__
    if parse:
        return dict(bytes=n,sha256=h.hexdigest(),records=count,paid=paid,E=E,event_rows=events,cumulative=curr,projections=projection,pre=pre,parse_error=bad)
    return dict(bytes=n,sha256=h.hexdigest())
def result_ok(result,row):
    # E3-f: natural number top-level, full textual compound otherwise.
    if row['op'] in ('size','check'):return type(result)==int and result==row['value']
    # Permit only whitespace adjacent to printed tuple delimiter; no normalization of tag/numeric spelling.
    return isinstance(result,str) and result.replace(', ', ',')==row['shown']
def capture(exe,lock,doc,row):
    observer=row.get('observer','ordinary')
    grant=row.get('grant',[row['W'],row['C']] if 'W' in row else None)
    b=encode(make_start(doc,row['op'],row['args'],*grant,row['key']))
    assert len(b)==row['bytes'] and sha(b)==row['sha256'],row['key']
    with (open(lock,'a+b') if lock is not None else nullcontext()) as lk:
        if lk is not None:fcntl.flock(lk,fcntl.LOCK_EX)
        with tempfile.TemporaryFile(dir=D) as out,tempfile.TemporaryFile(dir=D) as err:
            begin=time.monotonic();ex=None;fault=None
            try:
                status=subprocess.run([str(exe),'DOT0303/'+row['key'],observer,'program-stdin',str(len(b))],input=b,stdout=out,stderr=err,timeout=40,preexec_fn=limits,check=False)
                ex=status.returncode
            except subprocess.TimeoutExpired:fault='timeout'
            except OSError as e:fault='launch-error-'+str(e.errno)
            o=readlines(out,True);se=readlines(err)
            if o['bytes']>LIMIT or se['bytes']>LIMIT:fault='stream-cap'
            if ex is not None and ex<0 and fault is None:fault='signal-'+str(-ex)
            p=o.pop('projections')
            if fault is None and ex==0 and o['parse_error'] is None and o['pre']==0 and len(p)==1 and se['bytes']==0:
                if 'result' in p[0]:
                    outcome='return';value=p[0]['result']
                elif 'stop' in p[0]:
                    outcome={'W':'work','C':'construction'}.get(p[0]['stop'].get('axis','host'),p[0]['stop'].get('axis','host'));value=None
                elif 'failure' in p[0]:outcome='failure';value=None
                else:outcome='unknown';value=None
            else:
                outcome='incomplete' if fault else 'tool-error' if ex==2 else 'pre-entry' if o['pre'] else 'bad-capture'
                value=None
            result=dict(key=row['key'],observer=observer,outcome=outcome,result=value,exit=ex,incomplete=fault,wall_s=round(time.monotonic()-begin,4),stdout=o,stderr=se,projection_count=len(p))
            expected=row.get('outcome','return')
            expected_paid=row.get('paid',[row['W'],row['C']] if 'W' in row else None)
            good=outcome==expected and o['paid']==expected_paid and o['cumulative']==expected_paid and o['E']==row['E']
            if expected=='return':good=good and result_ok(value,row)
            if observer=='linked-exact':
                result['linked']=[p[0].get('selected_debit'),p[0].get('available')] if len(p)==1 else None
                good=good and result['linked']==row['linked']
            result['pass']=good
            if not good:
                err.seek(0);result['stderr_sample']=err.read(1800).decode('utf-8','replace')
            if not good or row['key']=='0001-fromnat':
                # Save one complete small native capture for inspection, plus up-to-cap failed samples.
                out.seek(0);preview=out.read(48*1024)
                (D/('CAPTURE-'+row['key']+'-'+observer+'.txt')).write_bytes(preview)
            return result
def main():
    ap=argparse.ArgumentParser();ap.add_argument('exe',type=Path);ap.add_argument('lock');ap.add_argument('--limit',type=int,default=2000);ap.add_argument('--smoke',action='store_true');a=ap.parse_args()
    exe=a.exe.resolve();doc=json.loads((D/'PROGRAM.json').read_bytes())
    for line in (D/'NATIVE-FREEZE.sha256').read_text().splitlines():
        h,p=line.split(maxsplit=1);assert sha((D/p).read_bytes())==h,p
    print('executable sha256',sha(exe.read_bytes()),flush=True)
    rows=[json.loads(x) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for x in p.read_text().splitlines()]
    rows += [json.loads(x) for x in (D/'CONTROL-PREDICTIONS.jsonl').read_text().splitlines()]
    assert len(rows)<=a.limit
    if a.smoke:
        # predeclared fixed smoke: first ordinary plus first ruled-check case.
        rows=[rows[0],next(r for r in rows if r['op']=='check')]
    total=0;good=0;streak=0
    paths={}
    for i,row in enumerate(rows):
        r=capture(exe,a.lock,doc,row);total+=1;good+=int(r['pass'])
        k=i//250
        if k not in paths:
            p=D/(('SMOKE' if a.smoke else 'NATIVE')+f'-{k+1:02}.jsonl')
            p.write_text('');paths[k]=p
        with paths[k].open('a') as f:f.write(json.dumps(r,separators=(',',':'))+'\n')
        if i%50==0 or not r['pass']:print(i+1,row['key'],r['outcome'],r['pass'],r['stdout']['paid'],flush=True)
        streak=0 if r['pass'] else streak+1
        if streak>=3:print('STOP: three consecutive unexpected outcomes; remaining NOT RUN',flush=True);break
    print('native attempted',total,'passed',good,'remaining',len(rows)-total,flush=True)
if __name__=='__main__':main()
