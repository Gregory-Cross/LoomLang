"""Read certificate memberships only; no acceptance review of earlier Dot work."""
import json,pathlib,sys
P=pathlib.Path;HERE=P(__file__).resolve().parent
m=json.load((HERE/'ORIGINAL-SHARDS.json').open());d={}
for k,n,c in m['files']:
 rows=[json.loads(l) for l in (HERE/n).open()];assert len(rows)==c;d.setdefault(k,[]).extend(rows)
a=d;b=json.load(open(sys.argv[1]));cs=[set(map(tuple,x)) for x in a['cores']]
orig=[(r['phase'],r['parity'],set(map(tuple,r['states']))) for r in a['rows']]
trim=[(int(ph) if ph!='L' else 4,S[0][0]%2,set(map(tuple,S))) for ph,S in b['states']]
print('same phase/parity trimmed row subset of some original row',sum(any((p,k)==(ph,par) and T<=S for p,k,S in orig) for ph,par,T in trim),'of',len(trim))
print('trimmed subset core',sum(T<=cs[par] for _,par,T in trim))
print('original row subset of some same phase/parity trimmed',sum(any((p,k)==(ph,par) and S<=T for ph,par,T in trim) for p,k,S in orig),'of',len(orig))
u=set.union(*(x[2] for x in trim));v=set.union(*(x[2] for x in orig))
print('memberships trimmed, original',sum(len(x[2]) for x in trim),sum(len(x[2]) for x in orig),'distinct',len(u),len(v),'overlap',len(u&v))
for i,(p,k,T) in enumerate(trim):
 if not any((p,k)==(q,t) and T<=S for q,t,S in orig):print('not wholly included',i,p,sorted(T))
