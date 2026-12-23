import json,gzip
T='/tmp/claude-0/repo/compiler/m2/editions/E3/tests/'
rec={(a,b):c for a,b,c in (json.loads(l) for l in gzip.open(T+'records.jsonl.gz','rt',encoding='utf-8',newline='\n'))}
exp={r['name']:r for r in map(json.loads,open(T+'expected.jsonl'))}
import collections; c=collections.Counter()
for l in open('mine.jsonl'):
    n,o,code,out,m=json.loads(l); e=exp[n]['answers'][o]
    if code!=e['exit']: print('EXIT',n,o,code,m,'| stored',e.get('words') or e['ending']); c['exit']+=1; continue
    if code==0:
        ok=out==rec[n,o]; c['record equal' if ok else 'record DIFFERENT']+=1
        if not ok:
            a,b=rec[n,o].split('\n'),out.split('\n'); i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),-1); print('DIFF',n,o,len(a),len(b),i); print(' S',a[i][:3000]); print(' M',b[i][:3000])
    else:
        w=e.get('words_on_main',e['words']); import re
        k=lambda s: re.findall(r'has (\d+) pre-entry',s) or ('byte '+re.findall(r'at byte (\d+)',s)[0] if 'at byte' in s else 'operand' if 'live' in s and 'operand' in s else 'doc')
        ok=k(w)==k(m); c['refusal same kind and number' if ok else 'refusal DIFFERENT']+=1
        if not ok: print('REF',n,o,m,'| stored',w)
print(c)
