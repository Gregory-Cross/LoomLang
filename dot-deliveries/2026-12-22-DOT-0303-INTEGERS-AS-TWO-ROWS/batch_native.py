"""Resume identical frozen starts, bounded batches to reduce queue lock contention."""
import argparse,fcntl,json,time
from pathlib import Path
from native import capture,sha,D
ap=argparse.ArgumentParser();ap.add_argument('exe',type=Path);ap.add_argument('lock');a=ap.parse_args()
exe=a.exe.resolve();doc=json.loads((D/'PROGRAM.json').read_bytes())
for line in (D/'NATIVE-FREEZE.sha256').read_text().splitlines():
    h,p=line.split(maxsplit=1);assert sha((D/p).read_bytes())==h,p
print('executable sha256',sha(exe.read_bytes()),flush=True)
rows=[json.loads(x) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for x in p.read_text().splitlines()]
rows += [json.loads(x) for x in (D/'CONTROL-PREDICTIONS.jsonl').read_text().splitlines()]
finished={(r['key'],r['observer']):r for p in sorted(D.glob('NATIVE-*.jsonl')) for r in map(json.loads,p.read_text().splitlines())}
assert all(k in {(r['key'],r.get('observer','ordinary')) for r in rows} for k in finished)
pending=[r for r in rows if (r['key'],r.get('observer','ordinary')) not in finished]
print('already committed ledger rows',len(finished),'pending',len(pending),flush=True)
batch=0;total=0;good=0;streak=0
while pending and streak<3:
    before=time.monotonic()
    with open(a.lock,'a+b') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX);wait=time.monotonic()-before;start=time.monotonic();n=0;batch+=1
        while pending and n<60 and streak<3 and time.monotonic()-start<5:
            row=pending.pop(0);r=capture(exe,None,doc,row);total+=1;n+=1;good+=int(r['pass'])
            p=D/f'NATIVE-BATCH-{1+(total-1)//250:02}.jsonl'
            with p.open('a') as f:f.write(json.dumps(r,separators=(',',':'))+'\n')
            if not r['pass']:print('unexpected',row['key'],r['outcome'],r['stdout']['paid'],flush=True)
            streak=0 if r['pass'] else streak+1
    print('batch',batch,'wait_s',round(wait,3),'elapsed_s',round(time.monotonic()-start,3),'starts',n,'completed',total,'passed',good,flush=True)
print('native attempted this resume',total,'passed',good,'earlier',len(finished),'remaining',len(pending),flush=True)
