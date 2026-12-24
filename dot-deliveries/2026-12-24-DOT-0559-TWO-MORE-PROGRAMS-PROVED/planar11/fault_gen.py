"""Construct frozen separating controls from the bound triangle, no expected-output computation."""
import pathlib,json,copy,hashlib,sys
src=pathlib.Path(sys.argv[1]); raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()=='9d945226e12233af70aff2a39b2b6781cb2a17e2b8e726926b1896c947a9383f'
d=json.loads(raw)['data']; e=d['evidence']; base=[d['question']['n'],d['question']['edges'],0,[e[k] for k in ('rotations','darts','faces','forest')]]
cases=[]
z=copy.deepcopy(base);z[3][2][0].pop();cases.append(('missingFace',z))
z=copy.deepcopy(base);z[3][1][0][4]=0;cases.append(('wrongOpposite',z))
z=copy.deepcopy(base);z[3][2][0]=[0,4,2];z[3][1][4][3]=1;z[3][1][2][3]=2;cases.append(('wrongSuccessor',z))
z=copy.deepcopy(base);z[3][3][1][1]=2;cases.append(('wrongDepth',z))
z=[1,[[0,0],[0,0]],0,[[[0,2,1,3]],[[0,0,0,0,1],[0,2,0,2,0],[0,1,0,3,3],[0,3,0,1,2]],[[0,3,1,2]],[[0,0,2]]]];cases.append(('torusEuler',z))
def v(x):return f'(.nat {x})' if type(x)==int else '(.tuple ['+', '.join(map(v,x))+'])'
print('import PlanarFaults\nnamespace LoomE3.ShelfPlanar\nopen LoomE3.FiniteRun\nset_option maxRecDepth 100000\nset_option maxHeartbeats 0')
for name,z in cases:
 print(f'def {name} : Value := {v(z)}')
 print(f'theorem {name}Reject : ∃ o, Runs program none {name} ⟨1000000,1000000⟩ o ∧ o.result≠.returned (.case ⟨"planar",3⟩ 0 .empty) := by\n  exact finishedRejectSound (fuel:=20000) (by rfl)')
 print(f'#print axioms {name}Reject')
print('end LoomE3.ShelfPlanar')
