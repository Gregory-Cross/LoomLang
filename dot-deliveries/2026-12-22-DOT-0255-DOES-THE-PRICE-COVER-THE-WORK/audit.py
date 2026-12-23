"""Source-only static census and small algebra checks; no repository imports."""
from pathlib import Path
import hashlib,json,re,sys
p=Path(__file__).resolve().parent
root=p.parent
bindings=json.loads((root/'public-inputs.json').read_text())
for r in bindings['files']:
    assert hashlib.sha256((root/'inputs'/r['path']).read_bytes()).hexdigest()==r['sha256'],r['path']
files=[r['path'] for r in bindings['files'] if r['path'].endswith(('.c','.h'))]
selected=(
 'a1.h','a1_nat.h','a1_runtime.c','a1_nat.c','a1_case.h','a1_analysis.h',
 'a1_order.h','m1_nat.h','m1_nat.c','live.h','live.c','m1_runtime.h','m1_internal.h'
)
# Strip comments and string literals preserving newlines so lexical loop locations
# are exact. This intentionally includes inactive conditional branches.
skip=re.compile(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',re.S)
def strip(s):
    return skip.sub(lambda m: ''.join('\n' if ch=='\n' else ' ' for ch in m.group()),s)
rows=[]
counts={}
Q=0
for name in files:
    data=(root/'inputs'/name).read_bytes()
    if Path(name).name in selected: Q+=len(data)
    lines=data.decode('utf-8').splitlines()
    clean=strip(data.decode('utf-8')).splitlines()
    assert len(lines)==len(clean)
    cnt=0
    for i,(l,c) in enumerate(zip(lines,clean),1):
        for m in re.finditer(r'\b(for|while)\s*\(|\bdo\b\s*\{',c):
            rows.append((name,i,m.group().replace('\t',' '),l.strip().replace('\t',' ')))
            cnt+=1
    counts[name]=cnt
(p/'LOOP-INDEX.tsv').write_text('source\tline\tkeyword\tline_text\n'+'\n'.join('\t'.join(map(str,r)) for r in rows)+'\n',encoding='utf-8')
# Small independent mathematical controls for pricing dominant loop units.
# No enormous values or runtime input generated.
def bits(x): return max(1,x.bit_length())
def ell(w): return (w+31)//32
def words(v):
    return [(v>>(32*i))&((1<<32)-1) for i in range(ell(bits(v)))]
def compare_scan(x,y):
    a,b=bits(x),bits(y)
    if a!=b:return 0
    n=0
    for i in range(a-1,-1,-1):
        n+=1
        if ((x>>i)&1)!=((y>>i)&1): break
    return n
pairs=0
for x in list(range(16))+[2**31,2**32,2**32+1]:
 for y in list(range(16))+[2**31,2**32,2**32+1]:
    a,b=bits(x),bits(y);m=max(a,b);p_=bits(2*(a+b+2))
    wa=a+b+3*(m+1)+4*p_
    ws=a+b+a+4*p_+2*(m+1)
    wc=a+b+3+4*p_+1+(2*m if a==b else 0)
    cadd,csub=bits(x+y),bits(max(0,x-y))
    assert m<wa and m<ws
    assert 2*compare_scan(x,y)<wc
    assert ell(cadd)<=m+1 and ell(csub)<=a
    pairs+=1
# Count actual pairs visited by the healthy distinct-index nested loop
# on up to eight ordinary distinct handles; compare symbolic count.
calls=0
for k in range(1,9):
    visits=sum(1 for j in range(k) for l in range(j))
    assert visits==k*(k-1)//2
    calls+=1
# Cumulative release/storage amortization is pure combinatorics on a toy ledger.
# Compare a sum of complete formations, including one explicit empty tuple.
forms=[(0,1),(1,2),(2,3),(3,4)]
assert sum(j for j,c in forms)<=sum(c for j,c in forms)
summary={
    'python':sys.version,
    'input_hashes':len(bindings['files']),
    'lexical_loop_locations':len(rows),
    'per_file_loop_locations':counts,
    'nonprinter_source_bytes_Q':Q,
    'arithmetic_width_pairs':pairs,'small_call_arities':calls,
    'toy_formation_rows':len(forms),
    'note':'All finite author desk controls only; inactive preprocessor branches included in loop index, not in normal theorem.'
}
(p/'AUDIT.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2))
