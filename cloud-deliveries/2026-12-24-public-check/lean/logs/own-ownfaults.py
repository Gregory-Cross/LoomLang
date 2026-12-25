import subprocess,shutil,os,time,sys,re
from pathlib import Path
S=Path('$S');C=S/'leanclone'
P='reference/lean/E4/LoomE4/Price.lean'
F=[('product working space 7p for 8p',P,'(R + 8 * pw a b)','(R + 7 * pw a b)'),
('right shift working space 3p for 4p',P,'work := a + b + R + 4 * bits (2 * (a + 2))','work := a + b + R + 3 * bits (2 * (a + 2))'),
('far right shift has 2 steps for 1',P,'(if b ≤ bits a then b + R else 1)','(if b ≤ bits a then b + R else 2)'),
('left shift p from R+3 for R+2',P,'4 * bits (2 * (R + 2)) + (b + R), cons := a + y','4 * bits (2 * (R + 3)) + (b + R), cons := a + y'),
('zero divisor costs 1 less work',P,'(a + b + 3 + 1) 3','(a + b + 3) 3'),
('or pays room min(a,b)',P,'let R := max a b\n  { row := .orNatural','let R := min a b\n  { row := .orNatural'),
('sorry in place of a proof','reference/lean/E4/LoomE4/Steps.lean','  rw [fromPlaces_range, Nat.mod_eq_of_lt (lt_two_pow_bits n)]\n','  sorry\n'),
('an added axiom, word split by a comment, used','reference/lean/E4/LoomE4/Steps.lean','theorem fromPlaces_range','axiom/- -/ cheat : ∀ n : Nat, bits n = 1\ntheorem cheated : bits 2 = 1 := cheat 2\n\ntheorem fromPlaces_range'),
('one character of the page of division changed','compiler/m2/editions/E4/DIVISION-PRICE.md','2^p ≥ 16','2^p ≥ 15'),
]
env={**os.environ,'ELAN_HOME':str(S/'elan'),'PATH':f"{S/'elan/bin'}:{os.environ['PATH']}"}
T=S/'leanfault'
def fresh():
    shutil.rmtree(T,ignore_errors=True)
    for d in ('reference/lean','compiler/m2/editions/E3','compiler/m2/editions/E4','docs/spec/evaluator'):shutil.copytree(C/d,T/d)
    (T/'reference/ocaml').mkdir();shutil.copy(C/'reference/ocaml/PROGRAM-INPUT.md',T/'reference/ocaml')
def run(*a):
    p=subprocess.run(a,cwd=T/'reference/lean/E4',env=env,capture_output=True,text=True);return p.returncode,p.stdout+p.stderr
fresh()
print('control',[run('python3','-B',f'checks/{c}.py')[0] for c in('pins','quotes','build','later','testset')],flush=True)
for t,f,a,b in F:
    fresh();q=T/f;x=q.read_text(encoding='utf8');assert x.count(a)==1,(t,x.count(a));q.write_text(x.replace(a,b),encoding='utf8')
    t0=time.time();res=[]
    if f.startswith('compiler'):
        for c in('pins','quotes'):
            r,o=run('python3','-B',f'checks/{c}.py');res.append(f'{c}.py exit {r}: {o.strip().splitlines()[0][:200]}')
    else:
        r,o=run('lake','build');e=[l for l in o.splitlines() if 'error:' in l or 'warning:' in l];res.append(f'lake build exit {r}: {len(e)} error or warning lines; '+(e[0][:200] if e else ''))
        r1,o1=run('python3','-B','checks/build.py');res.append(f'build.py exit {r1}: {o1.strip().splitlines()[-1][:160]}')
        if r==0 or True:
            rr,oo=run('lake','build','e4run')
            if rr==0:
                for c in('later','testset'):
                    r2,o2=run('python3','-B',f'checks/{c}.py');l=[x for x in o2.splitlines() if 'differ' in x or 'test set' in x];res.append(f'{c}.py exit {r2}: '+(l[1] if c=='later' and len(l)>1 else l[0] if l else '')[:200])
            else:res.append('e4run does not build')
    print(f'* {t} ({time.time()-t0:.0f} s)\n    '+'\n    '.join(res),flush=True)
shutil.rmtree(T)
