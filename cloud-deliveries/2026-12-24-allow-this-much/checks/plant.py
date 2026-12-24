"""Plant one change at a time in a Lean file and say what Lean says.  plant.py LAKE_FOLDER NAME... (names of FAULTS)
Each must be noticed; the unchanged file must pass first."""
import subprocess,sys,pathlib,re,os
A='Shelf/Allowance.lean';T='Shelf/Table/Allowance.lean'
FAULTS={
 'sum':(A,[('12 * bits (6 * bits n + 4)), 2 + n * (3','11 * bits (6 * bits n + 4)), 2 + n * (3','eleven powers in place of twelve in the formula'),
           ('⟨30 + n * (14','⟨30 + (n - 1) * (14','one turn left out'),
           ('2 + n * (3 * bits n + 2)⟩\n\ntheorem upTo','2 + n * (2 * bits n + 2)⟩\n\ntheorem upTo','the construction of the sum forgotten')]),
 'table':(T,[('r*rowW d A,','r*rowW d b,','the sum of the reads taken as no longer than one number'),
             ('u*(34*d+22+b)+r*rowW','u*(33*d+22+b)+r*rowW','33 for each level of a change in place of 34'),
             ('(hk:∀ j∈ks,j.length=d)\n    (hv:∀ kv∈xs,bits kv.2≤b) (hg','(hk:∀ j∈ks,j.length≤d)\n    (hv:∀ kv∈xs,bits kv.2≤b) (hg','ways that may be too short')]),
 'squares':('SquaresProof.lean',[('orderOf (a*a) (n+b*b)','orderOf (a*a) (n+a*b)','a wrong equation as the answer'),
             ('def price (x : Value) := entryQuote.price + bodyPrice x','def price (x : Value) := bodyPrice x','entry not paid'),
             (' | .tuple [.nat n,.nat a,.nat b]',' | .tuple [.nat n,.nat b,.nat a]','a and b exchanged')]),
}
folder=pathlib.Path(sys.argv[1]);env=dict(os.environ)
extra=pathlib.Path(__file__).with_name('plant_more.py')
if extra.exists():exec(extra.read_text())
def lean(f):
    p=subprocess.run(['lake','env','lean',f],cwd=folder,capture_output=True,text=True,timeout=300);return p.returncode,p.stdout+p.stderr
for name in sys.argv[2:]:
    f,changes=FAULTS[name];path=folder/f;whole=path.read_text();seen=0
    code,out=lean(f);print(f'{name}: unchanged',"passes" if code==0 else "FAILS "+out[:200],flush=True)
    for i,(old,new,why) in enumerate(changes):
        assert whole.count(old)>=1,(why,old)
        g=path.with_name(f'Planted{i}{path.name}');g.write_text(whole.replace(old,new,1))
        code,out=lean(str(g.relative_to(folder)));g.unlink()
        first=next((x for x in out.splitlines() if 'error' in x),'').split('error:')[-1].strip()[:110]
        seen+=code!=0;print(f'  {"noticed" if code else "NOT NOTICED"}: {why} | {first}',flush=True)
    print(f'{name}: {seen} noticed of {len(changes)}')
