"""Generate Lean site categories and concrete count equality lemmas from
bound exact P08 constructor source, using frozen 0577 syntax_bound parser."""
import sys,json
sys.path.insert(0,sys.argv[1])
from syntax_bound import load
b=load(sys.argv[2])
N=20
special={('check','s118'),('rows','s117'),('prod','s14')}
cats={'.get':1,'.len':2,'.compare':3,'.sub':5,'.add':6,'.mul':7,'.divmod':8,'.shr':9,'.band':10}
sites={i:[] for i in range(1,11)}
def cadd(a,b):return [x+y for x,y in zip(a,b)]
def cmb(*a):return [max(r) for r in zip(*a)] if a else [0]*N
def one(i):return [int(i==j) for j in range(N)]
def csum(xs):
 r=[0]*N
 for x in xs:r=cadd(r,x)
 return r
def walk(e,mask={},save=False):
 op=e[0];site=tuple(json.loads(x) for x in e[1])
 if op in ('.loc','.lit'):return one(0)
 if op=='.prim':
  k=4 if site in special else cats[e[2]]
  if save:sites[k].append(site)
  return csum([walk(e[3],mask,save),walk(e[4],mask,save),one(k)])
 if op=='.get':
  if save:sites[1].append(site)
  return csum([walk(e[2],mask,save),walk(e[3],mask,save),one(1)])
 if op=='.len':
  if save:sites[2].append(site)
  return csum([walk(e[2],mask,save),one(2)])
 if op=='.letIn':return csum([walk(e[2],mask,save),walk(e[3],mask,save)])
 if op=='.call':return csum([one(0),one(11+int(e[2])),*(walk(a,mask,save) for a in e[3])])
 if op=='.caseOf':
  assert e[5]=='none'
  return cadd(walk(e[2],mask,save),cmb(*(walk(a[1],mask,save) for a in e[4] if site not in mask or mask[site]==a[0])))
 raise AssertionError(op)
for e in b.values():walk(e,save=True)
print('import StaticCounts\nimport Shelf4.Prime.Program\nnamespace LoomE4.Cost581\nset_option maxRecDepth 100000\nset_option maxHeartbeats 30000000')
print('def quoteCategory (s:Site) : Nat :=\n  let key := (s.definition,s.occurrence)\n  ')
for k,ls in sites.items():
 print('  if ('+str(ls).replace("'",'"')+':List (String×String)).contains key then '+str(k)+' else')
print('  0')
print('def maskAt (target:Site) (j:Nat) (s:Site) (k:Nat) : Bool := if s=target then decide (k=j) else true')
print('def allMask (_:Site) (_:Nat) : Bool := true')
spec=[('check0','check','s27','0'),('check1','check','s27','1'),('check2','check','s27','2'),('prime0','prime','s18','0'),('prime1','prime','s18','1'),('rowsBody','rows','s0','0'),('rowsEnd','rows','s0','1')]
for label,body,site,j in spec:
 m=f'(maskAt ⟨"{body}","{site}"⟩ {j})'
 ct=walk(b[body],{(body,site):j})
 print(f'def count_{label} : List Nat := {ct}')
 print(f'theorem counts_{label} : (List.range 20).map (countV quoteCategory {m} Generated.body_{body}) = count_{label} := by decide')
 print(f'#print axioms counts_{label}')
print('end LoomE4.Cost581')
