from study import *
import time,signal,fcntl,os
signal.signal(signal.SIGALRM,limit_handler)
ds={'system':(load(D/'system-old-program.json'),load(D/'system-new-program.json'))}
ns=list(range(129,160))
while ns:
    with open(os.environ['LOOM_LOCK'],'a+b') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX);t=time.monotonic()
        while ns and time.monotonic()-t<4:
            n=ns.pop(0);r=runrow('system','dense-'+str(n),spay([[1]*n for _ in range(n)],[n]*n,n,['solution',1,[1]*n]),'truth.1(⟨⟩)',None,'envelope-system',ds)
            with (D/'SYSTEM-REFINEMENT.jsonl').open('a') as f:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
            print(n,r['old'].get('price',r['old'].get('incomplete')),r['new'].get('price',r['new'].get('incomplete')),flush=True)
