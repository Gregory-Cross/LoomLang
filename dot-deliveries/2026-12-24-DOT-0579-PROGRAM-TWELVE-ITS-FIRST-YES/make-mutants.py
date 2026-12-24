"""Generate literal-only AST mutation panel from exact concatenated 0573 program."""
import re, pathlib, hashlib
P=pathlib.Path(__file__).resolve().parents[1]
source=P/'work/Shelf/Poly/Program.lean'
s=source.read_text()
assert hashlib.sha256(source.read_bytes()).hexdigest()=='ab1f8bdbe7103cb65e7ebc662ad76eec3376bbfd6ffc484e543b4cb7b94667be'
mutants=[
('f_prime',22,[('s6',2,4)]),
('f_eisen',25,[('s29',0,1),('s48',0,1)]),
('f_eisen',25,[('s89',0,1)]),
('f_eisenlower',24,[('s22',0,1),('s45',0,1)]),
('f_claim',49,[('s59',0,'answer')]),
('f_monic',15,[('s5',0,1)]),
('f_monic',15,[('s43',1,2)]),
('f_eisenlower',24,[('s31',1,0)]),
]
out=['import Shelf.Poly.Program\nopen LoomE3\nnamespace EisenControls\n']
for i,(name,d,changes) in enumerate(mutants):
    m=re.search(r'def «body_'+name+r'» : Expr :=\n(.*?)\n\ndef',s,re.S)
    assert m
    body=m[1]
    for site,old,new in changes:
        a=f'(.lit ⟨"{name}", "{site}"⟩ (.nat {old}))'
        b=f'(.lit ⟨"{name}", "{site}"⟩ '+ ('(.case ⟨"answer",3⟩ 1 (.tuple []))' if new=='answer' else f'(.nat {new})') + ')'
        assert body.count(a)==1,(i,a)
        body=body.replace(a,b)
    out.append(f'def mutantBody{i} : Expr :=\n{body}\n')
    out.append(f'def mut{i} : Program := {{ Generated.program with defs := Generated.program.defs.set {d} {{ Generated.«definition_{name}» with body := .plain mutantBody{i} }} }}\n')
out.append('''
def zv (i : Int) : Value := match i with
  | .ofNat n => .case ⟨"zrow",2⟩ 0 (.nat n)
  | .negSucc n => .case ⟨"zrow",2⟩ 1 (.nat n)
def ll : List Value → Value
  | [] => .empty
  | a::as => .tuple [a,ll as]
def poly (f : List Int) : Value := ll (f.map zv)
def eis (f : List Int) (p s : Nat) : Value := .tuple [poly f,.case ⟨"claim",3⟩ 1 (.tuple [.nat p,.nat s])]
def badpayload : Value := .tuple [poly [2,0,1],.case ⟨"claim",3⟩ 1 .empty]
def category : End → String
  | .returned (.nat 0) => "zero"
  | .returned (.case c 1 (.tuple [])) => if c = ⟨"answer",3⟩ then "yes1" else "other"
  | .returned (.case c 0 (.tuple [])) => if c = ⟨"option",2⟩ then "none" else "other"
  | .cut _ => "cut"
  | _ => "other"
def test (name : String) (p : Program) (v : Value) (want : String) (g : Pair := ⟨1000000,1000000⟩) : IO Unit := do
  match runFor p none 100000 (start v g) with
  | none => IO.println s!"{name}: NOT RUN TO COMPLETION"
  | some o =>
    let got := category o.result
    IO.println s!"{name}: {if got == want then "MATCH" else "DIFF"} want={want} got={got} paid={repr (total o.trace)} events={o.trace.length}"
def rows : List (String × Program × Value × String × String) := [
  ("prime",mut0,eis [4,0,1] 4 0,"zero","yes1"),
  ("shift",mut1,eis [3,2,1] 2 2,"zero","yes1"),
  ("p-square",mut2,eis [4,4,1] 2 0,"zero","yes1"),
  ("lower",mut3,eis [2,3,1] 2 0,"zero","yes1"),
  ("payload",mut4,badpayload,"zero","yes1"),
  ("trailing-zero",mut5,eis [2,0,2,0] 2 0,"zero","yes1"),
  ("monicity",mut6,eis [2,4,2] 2 0,"zero","yes1"),
  ("base-case",mut7,eis [2,0,1] 2 0,"yes1","zero")]
def panel : IO Unit := do
  for (n,p,x,baseline,mutated) in rows do
    test (n++"-base") Generated.program x baseline
    test (n++"-changed") p x mutated
  test "positive-shift" Generated.program (eis [3,2,1] 2 1) "yes1"
  test "positive-linear" Generated.program (eis [2,1] 2 0) "yes1"
  test "reject-constant" Generated.program (eis [1] 2 0) "zero"
  test "exact-allow" Generated.program (eis [2,0,1] 2 0) "yes1" ⟨2897,234⟩
  test "short-work" Generated.program (eis [2,0,1] 2 0) "cut" ⟨2896,234⟩
  test "short-construction" Generated.program (eis [2,0,1] 2 0) "cut" ⟨2897,233⟩
#eval panel
end EisenControls
''')
(P/'work/Shelf/Poly/MutationPanel.lean').write_text('\n'.join(out))
