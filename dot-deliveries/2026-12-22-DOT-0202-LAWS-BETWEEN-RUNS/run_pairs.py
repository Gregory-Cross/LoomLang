"""Replay finite frozen pairs; regenerate grant/value-conditional pairs under mutations."""
from collections import Counter
from pathlib import Path
import json,hashlib
from pairs import LAWS,N,pair,raw,run
def put(p,v):Path(p).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def main():
    counts={}; examples={};table={};out=open('PAIR-DIGESTS-01.txt','w');part=1;nb=0
    for name,title in LAWS:
        entry=Counter()
        for i in range(N):
            d,b,o,a,c,valid,ok,why=pair(name,i)
            # exact pair identity over ordered documents + observer; no canonical-source conflation.
            line=f"{name},{i:04d},{hashlib.sha256(raw([d,b,'linked-exact',o])).hexdigest()}\n"
            if nb+len(line)>210000:out.close();part+=1;out=open(f'PAIR-DIGESTS-{part:02d}.txt','w');nb=0
            out.write(line);nb+=len(line);entry['attempted']+=1;entry['premise' if valid else 'outside']+=1
            if not valid:entry['outside:'+str(why)]+=1
            else:
                entry['holds' if ok else 'fails']+=1
                if not ok and name not in examples:examples[name]={'i':i,'first':d,'second':b,'first_record':a,'second_record':c}
        counts[name]=dict(entry)
        print(name,title,dict(entry),flush=True)
    out.close()
    put('BASELINE.json',counts);put('BASELINE-COUNTEREXAMPLES.json',examples)
    if examples:raise SystemExit('baseline relation discrepancy; do not tune away')
    for m in range(1,21):
        for name,title in LAWS:
            count=Counter();first=None
            for i in range(N):
                d,b,o,a,c,valid,ok,why=pair(name,i,m)
                count['attempted']+=1
                if valid:
                    count['premise']+=1
                    if not ok:
                        count['detected']+=1
                        if first is None:first=i
                else:count['outside']+=1
            table[f'M{m:02d}/{name}']={**dict(count),'first':first}
        print('mutation',m,'detected by',[l for l,_ in LAWS if table[f'M{m:02d}/{l}'].get('detected',0)],flush=True)
    put('MUTATION-MATRIX.json',table)
    remaining=set(range(1,21));rank=[]
    laws=list(LAWS)
    while laws:
        l,t=max(laws,key=lambda z:(len({m for m in remaining if table[f'M{m:02d}/{z[0]}'].get('detected',0)}),-int(z[0][1:])))
        added=[m for m in sorted(remaining) if table[f'M{m:02d}/{l}'].get('detected',0)]
        total=[m for m in range(1,21) if table[f'M{m:02d}/{l}'].get('detected',0)]
        rank.append({'law':l,'name':t,'new_mutations':added,'all_mutations':total})
        remaining.difference_update(added);laws.remove((l,t))
    put('RANKING.json',{'greedy':rank,'unobserved_mutations':sorted(remaining)})
if __name__=='__main__': main()
