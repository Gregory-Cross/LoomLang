"""Frozen wrong generator output recipes; actual kernel and printer/harness classification."""
import pathlib,sys,json,subprocess,re,hashlib
g=pathlib.Path(sys.argv[1]);examples=pathlib.Path(sys.argv[2]);lean=sys.argv[3];here=pathlib.Path(__file__).parent
cases=[
 ('literal','01','(.nat 2)','(.nat 3)'),
 ('operator','01','.add (.loc','.sub (.loc'),
 ('binder','01','"left"⟩ 0','"left"⟩ 1'),
 ('site','01','"right"⟩','"wrong"⟩'),
 ('call-target','05','.call ⟨"main", "go"⟩ 1','.call ⟨"main", "go"⟩ 0'),
 ('pattern-tag','05','.con1 ⟨"option", 2⟩ 1','.con1 ⟨"option", 2⟩ 0'),
 ('wrong-choice-count','05','⟨"option", 2⟩','⟨"option", 3⟩'),
 ('type-error','01','.prim ⟨"main", "sum"⟩ .add','.prim ⟨"main", "sum"⟩ .mul'),
 ('wrong-equation','01','(ev program.value vs «body_main»)','(some (.nat 77))'),
 ('vacuous-equation','01','theorem «main_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_main») :=\n  value_plain (d := «definition_main») rfl rfl','theorem «main_value» (vs : List Value) : program.value 0 vs = program.value 0 vs := rfl')
]
def run(file):
 r=subprocess.run([lean,'-j1','-s8192','--run',file],capture_output=True,timeout=120)
 b=r.stdout
 while b.startswith(b"'Generated."):_,_,b=b.partition(b'\n')
 return r.returncode,b
for tag,n,old,new in cases:
 a=(g/f'P{n}.lean').read_text();assert old in a,tag
 b=a.replace(old,new,1);f=g/f'mut-{tag}.lean';f.write_text(b)
 source=next(examples.glob(n+'-*/program.json'))
 ref=subprocess.check_output([sys.executable,'-B',here/'read_json.py',source])
 rc,data=run(f)
 h=subprocess.check_output([sys.executable,'-B',here/'check_equations.py',source])
 k=g/f'mut-{tag}.checked.lean';k.write_bytes(f.read_bytes()+h)
 rc2,data2=run(k)
 print(tag,'kernel',rc,'printer-matches',rc==0 and data==ref,'shape-kernel',rc2,'shape+printer-matches',rc2==0 and data2==ref,'sha',hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
