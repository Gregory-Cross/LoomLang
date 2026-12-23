import pathlib,json,sys,re
P=pathlib.Path;out=P(sys.argv[1]);out.mkdir(exist_ok=True);old=P(sys.argv[2]);tr=json.load(open(sys.argv[3]));ops=['22','3','33','4','5','6','7','G'];ph={'2':2,'3':3,'L':4};phases=[ph[p] for p,S in tr['states']]
def ll(xs):return '['+','.join(map(str,xs))+']'
def tup(xs):return '('+','.join(map(str,xs))+')'
def seq(xs):return '['+','.join(tup(x) for x in xs)+']'
def put(name,s):(out/(name+'.lean')).write_text('import CertificateEdges\nnamespace '+name+'\nopen CertificateCore\n'+s+'\nend '+name+'\n')
s=(old/'TrimEdge15.lean').read_text();th=re.findall(r'theorem [\s\S]+?#print axioms [^\n]+\n',s);assert len(th)==12
for i in range(0,12,3):put(f'ChunkTrim15_{i//3:02}',''.join(th[i:i+3]))
put('StructureGoals','def states : List (List Triple) := ['+','.join(seq(S) for p,S in tr['states'])+']\n'+'theorem exactRows : states.length = 37 := by decide\n#print axioms exactRows\ntheorem everyRowGoal : states.all (fun s => s.any goal) = true := by decide\n#print axioms everyRowGoal')
base='def phases : List Nat := '+ll(phases)+'\n'
rs=[(i,r,2 if k in ('2','22') else 3 if k in ('3','33') else 4) for i,(k,r) in enumerate(tr['roots'].items())]
put('StructureRoots',base+'def roots : List (Nat × Nat × Nat) := '+seq(rs)+'\ntheorem exactPhases : phases.length = 37 := by decide\n#print axioms exactPhases\ntheorem rootCount : roots.map (fun r => r.1) = [0,1,2,3,4,5,6,7] := by decide\n#print axioms rootCount\ntheorem rootPhases : roots.all (fun (_,r,p) => r < 37 && phases[r]?.getD 0 == p) = true := by decide\n#print axioms rootPhases')
base+='def allowed (p : Nat) : List Nat := if p == 2 then [0,1,2,3,4,5,6] else if p == 3 then [2,3,4,5,6] else [3,4,5,6,7]\ndef after (o : Nat) : Nat := if o == 0 then 2 else if o == 1 || o == 2 then 3 else 4\n'
rows=[]
for i,p in enumerate(phases):
 ee=[(ops.index(op),j) for x,op,j in tr['edges'] if x==i]
 rows.append(f'theorem row_{i} : (({seq(ee)} : List (Nat × Nat)).map Prod.fst == allowed {p} && ({seq(ee)} : List (Nat × Nat)).all (fun (op,j) => j < 37 && phases[j]?.getD 0 == after op)) = true := by decide\n#print axioms row_{i}\n')
for i in range(0,37,6):put(f'StructureRows{i//6:02}',base+''.join(rows[i:i+6]))
