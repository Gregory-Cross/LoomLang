"""usage: real.py DELIVERY E3BIN|- E4BIN|- E4MJS|- ID,ID,... [ordinary|linked-exact] [DEFINITION-OVERRIDES]
Runs the real evaluators, stream read on the fly. Checks each paid line: running pair = sum of debits. Compares with the
author's frozen prediction and, where he completed the run, with the SHA-256 of his output stream."""
import sys,json,subprocess,hashlib,time,re,threading
from interp import val; from start import start
d,b3,b4,mjs,ids=sys.argv[1:6];obs=sys.argv[6] if len(sys.argv)>6 else 'ordinary'
rows={r['id']:r for r in map(json.loads,open(d+'/CERTIFICATES-01.jsonl'))}
P={(p['id'],p['edition']):p for p in json.load(open(d+'/PREDICTIONS.json'))}
R={}
for ed in 3,4:
    for k in '12':
        for r in map(json.loads,open(f'{d}/E{ed}-RESULTS-0{k}.jsonl')): R[r['id'],ed,r['observer']]=r
for r in map(json.loads,open(d+'/E3-RETRY-01.jsonl')): R[r['id'],3,'retry']=r
deb=re.compile(rb'"event_debit":\[(\d+),(\d+)\]');com=re.compile(rb'"committed_pair":\[(\d+),(\d+)\]')
pub=re.compile(r'"result":("[^"]*"|\d+)')
bad=0
def run(who,ed,argv,raw,id):
    global bad
    t=time.time();p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    def feed():
        p.stdin.write(raw);p.stdin.close()
    threading.Thread(target=feed).start()
    H=hashlib.sha256();n=w=c=e=0;last=b'';good=True
    for l in p.stdout:
        H.update(l);n+=len(l);last=l
        m=com.search(l) if b'"kind":"private-event"' in l else None
        if m:
            q=deb.search(l);w+=int(q[1]);c+=int(q[2]);e+=1;good&=(w,c)==(int(m[1]),int(m[2]))
    p.wait();x=pub.search(last.decode()) if b'"public-projection"' in last else None
    res=json.loads(x[1]) if x else None;pr=P[id,ed]
    same=(res,[w,c],e)==(pr['result'],pr['paid'],pr['events']) and good and p.returncode==0
    a=R.get((id,ed,obs),{});a=a if not a.get('incomplete') else R.get((id,ed,'retry'),a)
    au='author NOT RUN' if a.get('incomplete') else 'none' if not a else f"input {'same' if a.get('input_sha256',a.get('sha'))==hashlib.sha256(raw).hexdigest() else 'DIFFERENT'}, output {'same' if a['stdout_sha256']==H.hexdigest() else 'differs'}"
    bad+=not same
    print(who,id,obs,res,w,c,'events',e,'MB',round(n/1e6,1),'s',round(time.time()-t,1),'= prediction' if same else 'DIFFERS',p.returncode,'|',au,flush=True)
for id in ids.split(','):
    x=val(rows[id]['input'])
    for who,ed,b in(('E3-ocaml',3,b3),('E4-ocaml',4,b4),('E4-mjs',4,mjs)):
        if b=='-': continue
        raw=start(x,id,ed,json.load(open(f'{d}/PROGRAM-E{ed}.json')))
        argv=[b,'DOT0319/'+id,obs,'program-stdin',str(len(raw))] if who!='E4-mjs' else ['node','--jitless',b,obs]
        if who=='E4-mjs': argv=['node','--max-old-space-size=2500',b,obs]
        run(who,ed,argv,raw,id)
print('differences from the predictions:',bad)
