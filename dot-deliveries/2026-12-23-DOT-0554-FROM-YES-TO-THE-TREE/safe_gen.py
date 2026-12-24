"""Generate result-leaf exclusion proof for two non-prime claim branches."""
import pathlib,sys,json
prior=pathlib.Path(sys.argv[2]);s=(prior/'resolve.py').read_text()
exec(s[:s.index("print('import")])
def proof(o):
 a=D['check']['sites'][o];tag=a[0]
 if tag=='literal':return '(Avoid.lit (by decide))' # Value has no DecidableEq; replace with intro h; cases h or simp
 if tag=='let':return f'(Avoid.letIn {proof(a[2])})'
 if tag=='case_of':
  assert a[4] is None
  branches=[proof(b) for _,b in a[3]]
  split='rcases h with '+' | '.join('h' for _ in branches)+'; ' if len(branches)>1 else ''
  choose='first | '+' | '.join('exact '+z for z in branches)
  return '(Avoid.caseOf (by simp [Value.none,option,yes]) (by intro j e h; simp only [List.mem_cons,List.not_mem_nil,or_false] at h; '+split+'all_goals cases h; all_goals '+choose+') (by simp))' 
 raise ValueError(a)
print('import Safe\nimport PrimeBridge\nimport SourcePath\nnamespace LoomE3.ShelfPrime\nopen LoomE3.Invert\nset_option maxRecDepth 20000')
# path to node using explicit term from root lexical env; find recursively:
def search(o,env,w):
 if o==w:return expr('check',o,env,[])
 a=D['check']['sites'][o];tag=a[0]
 todo=[]
 if tag=='let':todo=[(a[1],env),(a[2],['check.'+o]+env)]
 elif tag=='case_of':todo=[(a[1],env)]+[(b,['check.'+o+'.b'+str(j)]+env) for j,b in a[3]]
 elif tag in ('prim','call'):todo=[(b,env) for b in a[2]]
 elif tag=='get':todo=[(b,env) for b in a[1:]]
 elif tag=='length':todo=[(a[1],env)]
 for b,en in todo:
  r=search(b,en,w)
  if r:return r
def term(o):
 return proof(o).replace('(by decide)','(by simp [yes,truth,Value.empty])')
for o in ['s35','s128']:
 print(f'theorem safe_{o} : Avoid yes {search("s0",["check.input"],o)} := '+term(o))
print('end LoomE3.ShelfPrime')
