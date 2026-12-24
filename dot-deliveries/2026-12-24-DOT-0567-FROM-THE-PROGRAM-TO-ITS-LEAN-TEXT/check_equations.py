"""Independent equation-shape harness. The target uses the actual indexed Program body,
not a generator-supplied theorem name/body pair. Append after generated source."""
import json,sys
p=json.load(open(sys.argv[1]))['program']['definitions']
print('namespace EquationCheck')
print('open LoomE3 Generated')
print('noncomputable def rhs (p : Program) (f : Nat) (vs : List Value) : Option Value :=\n  match p.defs[f]? with\n  | none => none\n  | some d => match d.body with\n    | .plain e => ev p.value vs e\n    | .ruled rs => (firstMatch rs vs).bind fun r => ev p.value r.1 r.2')
for i,n in enumerate(p):
 print(f'example (vs : List Value) : Generated.program.value {i} vs = rhs Generated.program {i} vs := Generated.«{n}_value» vs')
print('end EquationCheck')
