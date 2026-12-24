"""The formulas of examples/allow.py against the Lean definitions, on random sizes.  formulas.py CLONE  (built)"""
import sys,subprocess,random
from pathlib import Path
c=Path(sys.argv[1]);sys.path.insert(0,str(c/'examples'));import allow,run
R=random.Random(3);L=[];P=[]
nat=lambda d:R.getrandbits(R.randint(1,d))
for _ in range(60):
    n=nat(50);L.append(f'L3 (LoomE3.First03.enoughFor {n})');P.append(allow.sum_to(n))
    d,u,r=R.randint(0,40),nat(6),nat(6);vs=[nat(40) for _ in range(u)];b=max(map(allow.bits,vs),default=1)
    ch=run.tag('list',0)
    for v in vs:ch=run.tag('list',1,(0,v,ch))
    rd=run.tag('list',0)
    for _ in range(r):rd=run.tag('list',1,(0,rd))
    L.append(f'L3 (LoomE3.TableShelf.tableAllowance {d} {u} {r} {b})');P.append(allow.table((d,ch,rd)))
    n,m=nat(9),nat(5);b=0
    while 2**b<n:b+=1
    L.append(f'L4 (LoomE4.ShelfRows.Price.grant {n} {m} {b})');P.append(allow.equations((n,(0,)*m)))
    n,s=R.randint(0,40),nat(9);L.append(f'L4 (LoomE4.Network.allowance {n} {s})');P.append(allow.network((n,(0,)*s)))
    n=nat(30);r=0 if n==0 else allow.isqrt(n-1)+1;q=sum(all(p%d for d in range(2,int(p**.5)+1)) for p in range(2,r));L.append(f'L4 (LoomE4.CountPrice.allowance {n} {r} {q})');P.append(allow.primes_below(n))
    n=nat(9);L.append(f'L4 (LoomE4.CountPrice.price (.nat {n}))')
    rows={r['name']:r for r in run.load((run.ROOT/'catalogue.json').read_bytes())};row=rows['19-primes-below'];t=run.load((run.ROOT/row['name']/'program.json').read_bytes())
    P.append(allow.count(run.make_start(t,'value',{'data':n,'grant':{'W':0,'C':0}},'a4-pair')[0])[:2])
f=c/'reference/lean/E4-shelf/FormulasTmp.lean'
f.write_text('import Shelf4\nimport Shelf.Allowance\nimport Shelf.Table.Allowance\ndef L3 (p : LoomE3.Pair) := (p.W, p.C)\ndef L4 (p : LoomE4.Pair) := (p.W, p.C)\n#eval IO.println (String.intercalate "\\n" (['+', '.join(x for x in L)+'].map fun p => s!"{p.1} {p.2}"))\n')
out=subprocess.run(['lake','env','lean',f.name],cwd=f.parent,capture_output=True,text=True);f.unlink()
got=[tuple(map(int,x.split())) for x in out.stdout.split('\n') if x[:1].isdigit()]
if len(got)!=len(P):print(out.stdout[:900],out.stderr[:300])
print(len(P),'values,',sum(a!=b for a,b in zip(got,P))+abs(len(got)-len(P)),'differ')
