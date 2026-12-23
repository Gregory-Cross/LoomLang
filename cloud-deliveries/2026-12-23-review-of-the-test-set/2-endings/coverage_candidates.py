# coverage_candidates.py SET : for each document error of my list, the set's documents refused with words of the same form (candidates, then read)
import json,re,sys,os,collections
def sig(w):
    w=re.sub(r'^program: ','',w); at=w.rsplit(' at /',1); m=at[0]; loc=at[1] if len(at)>1 else ''
    m=re.sub(r'choice name \S+','choice name',m); m=re.sub(r'"[^"]*"','""',m); m=re.sub(r'(site|local|at|in|definition|member|reference|root|by|a3[ab]-pair|outside) [\w.\-]*(?= |$)',lambda x:x.group(1),m); m=re.sub(r'byte \d+.*','',m)
    return re.sub(r'\s+',' ',m).strip()
S={}
for l in open(sys.argv[1]+'/expected.jsonl'):
    r=json.loads(l)
    for o,e in r['decided'].items():
        if e['ending']=='document error': S.setdefault(sig(e['words']),set()).add(r['name'])
M=collections.OrderedDict()
for r in map(json.loads,open('mine-evaluator.jsonl')):
    if r['ordinary']['ending']=='document error': M.setdefault(sig(r['ordinary']['words']),[]).append(r['name'])
used=set()
for k,v in M.items():
    s=sorted(S.get(k,())); used|=set(s); print(k,'|',len(v),v[:6],'|',s)
print('no reason of mine for:',[x for k,v in S.items() for x in v if x not in used], )
