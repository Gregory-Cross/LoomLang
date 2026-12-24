import pathlib,sys
s=pathlib.Path(__file__).with_name('resolve13.py').read_text();exec(s[:s.index("print('import")])
def proof(d,o):
 a=D[d]['sites'][o];tag=a[0]
 if tag=='literal':return '(TagAvoid.lit (by simp [yes,truth,Value.empty]))'
 if tag=='case':return '(TagAvoid.cas (by intro payload; simp [yes]))'
 if tag=='let':return f'(TagAvoid.letIn {proof(d,a[2])})'
 if tag=='case_of':
  assert a[4] is None
  branches=[proof(d,b) for _,b in a[3]]
  split='rcases h with '+' | '.join('h' for _ in branches)+'; ' if len(branches)>1 else ''
  choose='first | '+' | '.join('exact '+z for z in branches)
  return '(TagAvoid.caseOf (by simp [Value.none,option,yes]) (by intro j e h; simp only [List.mem_cons,List.not_mem_nil,or_false] at h; '+split+'all_goals cases h; all_goals '+choose+') (by simp))'
 raise ValueError(a)
def search(d,o,env,w):
 if o==w:return expr(d,o,env,[])
 a=D[d]['sites'][o];tag=a[0];todo=[]
 if tag=='let':todo=[(a[1],env),(a[2],[d+'.'+o]+env)]
 elif tag=='case_of':todo=[(a[1],env)]+[(b,[d+'.'+o+'.b'+str(j)]+env) for j,b in a[3]]
 elif tag in ('prim','call'):todo=[(b,env) for b in a[2]]
 elif tag=='get':todo=[(b,env) for b in a[1:]]
 elif tag=='length':todo=[(a[1],env)]
 for b,en in todo:
  r=search(d,b,en,w)
  if r:return r
print('import TagAvoid\nimport Plain13\nnamespace LoomE3.ShelfCode\nopen Invert\nset_option maxRecDepth 30000')
for d,o in [('check','s104'),('check','s117'),('strong','s0')]:
 print(f'theorem safe_{d}_{o} : TagAvoid yes {search(d,D[d]["root"],[d+"."+p for p in D[d]["parameters"]],o)} := '+proof(d,o))
print('end LoomE3.ShelfCode')
