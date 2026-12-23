"""Turn explicit original-core and earlier reduced finite proof objects into Lean propositions.
No proof production shortcut: each checks finite facts by kernel decide. No own prior acceptance claim.
"""
import pathlib,json,sys,collections
P=pathlib.Path;out=P(sys.argv[1]);prior=P(sys.argv[2]);orig=json.load(open(sys.argv[3]));out.mkdir(exist_ok=True)
T={'2':[2],'22':[2,2],'3':[3],'33':[3,3],**{str(i):[i] for i in range(4,8)},'G':[4]}
OP=['22','3','33','4','5','6','7','G'];PH={'2':2,'22':2,'3':3,'33':3,'4':4,'5':4,'6':4,'7':4,'G':4,'L':4}
def ll(a):return '['+','.join(map(str,a))+']'
def tup(a):return '('+','.join(map(str,a))+')'
def B(b):return str(b).lower()
def seq(s):return '['+','.join(tup(x) for x in s)+']'
def gad(k,w,a,side):return '('+tup(k)+','+ll(w)+','+str(a)+','+str({None:0,'low':1,'high':2,'left':1,'right':2}[side])+')'
def supports(ps):return '['+','.join('('+tup(s)+','+tup(t)+','+tup(k)+')' for s,t,k,w in ps)+']'
def edge(i,op,source,target,ps):
 gs={tuple(k):(w,a,side) for s,t,k,(w,a,side) in ps};g='['+','.join(gad(k,*v) for k,v in gs.items())+']'
 return f'theorem {i} : edgeOK {seq(source)} {seq(target)} {ll(T[op])} {B(op=="G")} {B(op not in ("22","3","33"))}\n  {supports(ps)}\n  {g} = true := by decide\n#print axioms {i}\n'
def chunked(prefix,rows,limit=6):
 for i in range(0,len(rows),limit):
  n=prefix+f'{i//limit:02d}';p=out/(n+'.lean');p.write_text('import CertificateEdges\nnamespace '+n+'\nopen CertificateCore\n'+ '\n'.join(rows[i:i+limit])+'\nend '+n+'\n')
# Original 14 core edges. Keep explicit original target set and concrete layer witnesses.
cc=orig['cores'];rows=[]
for p,op,ps in orig['core_edges']:
 q=(p+sum(T[op]))%2;rows.append(edge('core_'+str(p)+'_'+op,op,cc[p],cc[q],ps))
chunked('OriginalCore',rows,1)
# Earlier proof object is smaller than 7405 target facts; translate exactly as separate finite formalization.
trim=json.load(open(prior/'TRIMMED.json'));rw=json.load(open(prior/'ROOT-WITNESSES.json'));ew=json.load(open(prior/'EDGE-WITNESSES.json'));um=json.load(open(prior/'USED-MAPS.json'));rows=trim['states'];E=trim['edges'];mp={(op,i):(k,w) for op,i,w,k in um};es=collections.defaultdict(list)
for i,op,j,s,t,k in ew:
 key,w=mp[op,k];es[i,op,j].append((s,t,key,w))
assert len(es)==len(E)==197
edges=[edge('edge_'+str(i)+'_'+op,op,rows[i][1],rows[j][1],es[i,op,j]) for i,op,j in E]
chunked('TrimEdge',edges,12)
roots=[]
for op,r in trim['roots'].items():
 ps=[(s,w) for k,j,s,w in rw if (k,j)==(op,r)]
 roots.append(f'theorem root_{op} : rootCover {seq(rows[r][1])} {ll(T[op])} ['+','.join('('+tup(s)+','+ll(w)+')' for s,w in ps)+f'] = true := by decide\n#print axioms root_{op}')
chunked('TrimRoot',roots,2)
# Complete phase grammar and goal check, with each graph edge independently verified above.
phase=[PH[p] for p,S in rows];edgeList=[(i,OP.index(op),j) for i,op,j in E];rootList=[(list(T).index(op),r,PH[op]) for op,r in trim['roots'].items()]
struct=f'''import CertificateEdges
namespace TrimStructure
open CertificateCore
def states : List (List Triple) := [{','.join(seq(S) for p,S in rows)}]
def phases : List Nat := {ll(phase)}
def edges : List (Nat × Nat × Nat) := {seq(edgeList)}
def roots : List (Nat × Nat × Nat) := {seq(rootList)}
def allowed (p : Nat) : List Nat := if p == 2 then [0,1,2,3,4,5,6] else if p == 3 then [2,3,4,5,6] else [3,4,5,6,7]
def after (o : Nat) : Nat := if o == 0 then 2 else if o == 1 || o == 2 then 3 else 4
theorem everyRowGoal : states.all (fun s => s.any goal) = true := by decide
#print axioms everyRowGoal
theorem everyRootPhase : roots.all (fun (_,r,p) => r < states.length && phases[r]?.getD 0 == p) = true := by decide
#print axioms everyRootPhase
-- The direct root list covers the eight permitted starting kinds in T's order.
theorem rootCount : roots.map (fun r => r.1) = [0,1,2,3,4,5,6,7] := by decide
#print axioms rootCount
'''
# Avoid a single giant quadratic reduction; per row check exact allowed labels and phases.
for i,p in enumerate(phase):
 ee=[(op,j) for x,op,j in edgeList if x==i]
 struct+=f'theorem row_{i} : ({seq(ee)} : List (Nat × Nat)).map Prod.fst == allowed {p} && ({seq(ee)} : List (Nat × Nat)).all (fun (op,j) => j < states.length && phases[j]?.getD 0 == after op) = true := by decide\n#print axioms row_{i}\n'
struct+='end TrimStructure\n';(out/'TrimStructure.lean').write_text(struct)
print('files',len(list(out.glob('*.lean'))),'original core obligations',sum(len(x[-1]) for x in orig['core_edges']),'trim edges',len(E),'trim targets',len(ew),'trim roots',len(rw))
