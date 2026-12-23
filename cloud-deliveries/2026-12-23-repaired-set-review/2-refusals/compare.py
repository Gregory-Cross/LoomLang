"""stage 2: blind answers against the set. Usage: python3 -I compare.py TESTS BLINDDOCS"""
import json,gzip,sys,hashlib,os
T,B=sys.argv[1:]
A={(o:=json.loads(l))['document']:o for l in open('blind-answers.jsonl')}
R={(o:=json.loads(l))['name']:o for l in open(T+'/expected.jsonl')}
recs={}
for l in gzip.open(T+'/records-decided.jsonl.gz','rt'):
    k=json.loads(l); recs[k[0],k[1]]=k
print('record row',[type(x).__name__ for x in k],str(k)[:200])
ok=bad=0
from collections import Counter
C=Counter()
for n,a in A.items():
    b=open(B+'/'+n+'.json','rb').read(); r=R[n]
    same=hashlib.sha256(open(T+'/documents/'+n+'.json','rb').read()).hexdigest()==hashlib.sha256(b).hexdigest()
    for o in('ordinary','linked-exact'):
        e=r['decided'][o]; t=r['today'][o]
        k=a['kind']; k='run' if k=='report' and a['lines'][o]=='run' else k
        want={'refused':e['exit']==2,'report':e['exit']==0 and e['ending'] in('report','pre-entry'),'run':e['exit']==0 and e['ending'] not in('report','pre-entry')}[k]
        C[(k,e['ending'],e['exit'],want,same)]+=1
        if not want: print('DIFF',n,o,k,e)
        if k=='report':
            h=hashlib.sha256((a['lines'][o]+'\n').encode()).hexdigest(); print('line',n,o,h==e.get('sha256'))
    if a['kind']=='refused': print(n,'|',r['decided']['ordinary']['ending'],'|',r['decided']['ordinary'].get('words'),'' if r['decided']['ordinary']==r['decided']['linked-exact'] else '| LINKED '+str(r['decided']['linked-exact'].get('words')),'' if r['decided']['ordinary']==r['today']['ordinary'] else '| TODAY '+str(r['today']['ordinary']))
for k,v in C.items(): print(v,k)
