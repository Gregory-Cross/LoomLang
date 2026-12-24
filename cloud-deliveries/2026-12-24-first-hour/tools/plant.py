"""Plant faults in examples/bring.py and see whether test_bring.py notices. First without the evaluator, then with it for what is left.
usage: plant.py REPO EVALUATOR [word: only faults whose name has it]"""
import pathlib,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
R,EV=[pathlib.Path(x).resolve() for x in sys.argv[1:3]];src=(R/'examples/bring.py').read_text(encoding='utf-8')
P=[]
# every refusal, one after the other, taken out
for i,m in enumerate(re.finditer(r'(?<!def )need\(',src),1):
    line=src[:m.start()].count('\n')+1
    if '    if len(sys.argv)' in src.split('\n')[line-1]:continue
    P.append((f'refusal {i}, line {line}: '+src[m.start():m.start()+60].split('\n')[0],src[:m.start()]+'(lambda *a: None)('+src[m.end():]))
def swap(name,a,b):
    if a in src:assert src.count(a)==1,(name,src.count(a));P.append((name,src.replace(a,b)))
swap('edges turned round','edges.append([number(r[1], 1), number(r[2], 1)','edges.append([number(r[2], 1), number(r[1], 1)')
swap('start and end swapped','"s": s, "t": t','"s": t, "t": s')
swap('a point that cannot be reached is marked','int(x is not None) for x in far','1 for x in far')
swap('the claimed distance is mended','"distance": whole(distance)}','"distance": far[t - 1] or 0}')
swap('the walk is mended: cheapest of several edges','need(len(found) == 1, f"the path','need(len(found) >= 1, f"the path')
swap('cost without its sign','number(r[3])])','abs(number(r[3]))])')
swap('solution digits turned round','"".join(map(str, digits))','"".join(map(str, digits[::-1]))')
swap('the claim turned round','"claim": claim}','"claim": "solution"}')
swap('wires counted from 1','[number(x, 1) - 1 for','[number(x, 1) for')
swap('pairs mended to I < J','[[number(x, 1) - 1 for x in r[1:]] for r in rows]','[sorted(number(x, 1) - 1 for x in r[1:]) for r in rows]')
swap('pairs in another order','for x in r[1:]] for r in rows]','for x in r[1:]] for r in rows[::-1]]')
swap('allowance too small','return program, {"data": data, "grant": {"W": work,','return program, {"data": data, "grant": {"W": work // 9,')
if len(sys.argv)>3:P=[p for p in P if sys.argv[3] in p[0]]
def test(p,ev):
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t)/'examples';shutil.copytree(R/'examples',t);(t/'bring.py').write_text(p[1],encoding='utf-8')
        q=subprocess.run([sys.executable,'-B',t/'test_bring.py']+([str(EV)] if ev else []),capture_output=True,text=True)
        return q.returncode!=0,(q.stdout+q.stderr).strip().split('\n')[3 if 0 else -1][:80]
seen=0
with ThreadPoolExecutor(4) as pool:left=[p for p,(ok,_) in zip(P,pool.map(lambda p:test(p,0),P)) if not ok or print('noticed      |',p[0]) ]
seen=len(P)-len(left)
for p in left:
    ok,_=test(p,1);seen+=ok;print('noticed by 3 |' if ok else 'NOT NOTICED  |',p[0],flush=True)
print(f'{seen} of {len(P)} faults noticed')
