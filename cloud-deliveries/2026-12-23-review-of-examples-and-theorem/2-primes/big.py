"""usage: big.py DELIVERY E3BIN E4BIN E4MJS [N,N,...]. Real evaluators on larger primes, against priced() of interp.py, and one damaged certificate each."""
import json,sys,subprocess,re,threading,time
from interp import *; from start import start; import spec
d,b3,b4,m=sys.argv[1:5];LIST=sys.argv[5] if len(sys.argv)>5 else '3221225473,2147483647,1945555039024054273'
C=re.compile(rb'"committed_pair":\[(\d+),(\d+)\]')
def go(who,ed,n,c,lab):
    pr=json.load(open(f'{d}/PROGRAM-E{ed}.json'));x=(n,K('claim',0,c));raw=start(x,'big',ed,pr);v,w,co,e=priced(pr,x,3*10**6)
    argv=['node','--max-old-space-size=2500',m,'ordinary'] if who=='E4-mjs' else [b3 if ed==3 else b4,'DOT0319/big','ordinary','program-stdin',str(len(raw))]
    t=time.time();p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    threading.Thread(target=lambda:(p.stdin.write(raw),p.stdin.close())).start()
    k=by=0;q=None;l=b''
    for l in p.stdout:
        by+=len(l)
        if b'"kind":"private-event"' in l: k+=1;q=l
    a=C.search(q);res=json.loads(l)['projection']['result']
    print(who,n,lab,res,int(a[1]),int(a[2]),'events',k,'MB',by//10**6,'s',round(time.time()-t),'= my model' if (int(a[1]),int(a[2]),k,res.split('.')[0]+res.split('.')[1][0])==(w,co,e,v.ch+str(v.t)) else f'DIFFERS {v,w,co,e}',flush=True)
for n in map(int,LIST.split(',')):
    c=spec.cert(n);g,fs=c.v;bad=K('pcert',1,(g,fs[:-1]))
    for who,ed in(('E3-ocaml',3),('E4-ocaml',4),('E4-mjs',4)):
        if ed==3 and n>2**33: continue              # price above the grant of 10^7
        go(who,ed,n,c,'right')
        if who!='E4-mjs': go(who,ed,n,bad,'last row missing')
