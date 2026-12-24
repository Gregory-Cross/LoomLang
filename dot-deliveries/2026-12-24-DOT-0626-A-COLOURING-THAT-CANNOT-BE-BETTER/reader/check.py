"""Independent model of frozen hand statement, not Loom program."""
import pathlib, json, hashlib, collections, itertools
D=pathlib.Path(__file__).parent
def nat(x): return type(x) is int and x>=0
def check(fmt, cert):
    if type(cert) is not list or len(cert)!=5: return 2
    n,k,rows,colours,clique=cert
    if not nat(n) or not nat(k) or k>n: return 2
    if any(type(x) is not list for x in (rows,colours,clique)): return 2
    if (len(rows),len(colours),len(clique))!=(n,n,k): return 2
    if not all(nat(x) for x in colours+clique): return 2
    arcs=set()
    if fmt=='plain':
        if not all(type(row) is list and len(row)==n and all(nat(v) for v in row) for row in rows): return 2
        if any(v>1 for row in rows for v in row): return 3
        arcs={(u,v) for u,row in enumerate(rows) for v,value in enumerate(row) if value==1}
    elif fmt=='packed':
        if not all(nat(row) for row in rows): return 2
        if any(row>=2**n for row in rows): return 3
        # Decompose using repeated integer division, not the generator's shifts.
        for u,row in enumerate(rows):
            v=0
            while row:
                row,bit=divmod(row,2)
                if bit: arcs.add((u,v))
                v+=1
    else: raise ValueError(fmt)
    if any(u==v or (v,u) not in arcs for u,v in arcs): return 3
    if any(c>=k for c in colours): return 4
    if any(colours[u]==colours[v] for u,v in arcs): return 4
    if any(v>=n for v in clique): return 5
    if clique!=sorted(set(clique)): return 5
    if not set(itertools.permutations(clique,2))<=arcs: return 5
    return 1
p=D/'FROZEN.json'
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha==(D/'FROZEN.sha256').read_text().split()[0]
records=json.loads(p.read_text())['records']
results=[]; format_pairs=collections.defaultdict(dict)
for rec in records:
    result=check(rec['format'],rec['data'])
    results.append(dict(name=rec['name'],format=rec['format'],expected=rec['expected'],actual=result,agree=result==rec['expected']))
    format_pairs[rec['name']][rec['format']]=result
bad=[r for r in results if not r['agree']]
fmt_bad=[name for name,r in format_pairs.items() if r['plain']!=r['packed']]
out=dict(frozen_sha256=sha,records=len(results),paired_cases=len(format_pairs),expected_matches=len(results)-len(bad),paired_matches=len(format_pairs)-len(fmt_bad),counts=dict(sorted(collections.Counter(r['actual'] for r in results).items())),mismatches=bad,format_mismatches=fmt_bad,results=results)
(D/'RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({key:value for key,value in out.items() if key!='results'},indent=2))
assert not bad and not fmt_bad
