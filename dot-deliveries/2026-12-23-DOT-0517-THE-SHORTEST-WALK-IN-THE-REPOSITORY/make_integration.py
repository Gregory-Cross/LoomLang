import pathlib,sys,difflib,shutil
q=pathlib.Path(__file__).resolve().parent.parent
root=q/'work/reference/lean/E3'
base=q/'inputs/reference/lean/E3'
d=q/'delivery'
# New integration patch relative to split 0512 patch.
def edit(rel,fn):
 p=root/rel
 old=p.read_text()
 new=fn(old)
 assert new!=old
 p.write_text(new)
 return rel,old,new
items=[]
shortest='LoomE3/Programs/Shortest/'
def replace_all(s, pairs):
 for a,b in pairs:
  assert s.count(a)==1,(a,s.count(a))
  s=s.replace(a,b)
 return s
for name,pairs in {
 'WalkMath.lean':[('{s t es} (h : Walk G s t es) (hs : S s) (ht : T t)\n    (tight','{s t es} (_h : Walk G s t es) (hs : S s) (ht : T t)\n    (tight')],
 'FiniteLoop.lean':[('simp [loopEnv,Input.graph,List.getElem?_map,List.getElem?_eq_getElem hj]','simp [List.getElem?_map,List.getElem?_eq_getElem hj]')],
 'LocalEdge.lean':[('Bool.not_eq_true, beq_iff_eq, decide_eq_true_eq] at h','beq_iff_eq, decide_eq_true_eq] at h')],
 'OuterGuards.lean':[('simp only [hs,Bool.false_and,ite_false]','simp only [Bool.false_and]'),('simp only [ht,Bool.false_and,ite_false]','simp only [Bool.false_and]'),('simp only [show decide (1 ≤ q.n) = false by simp [hn],Bool.false_and,ite_false]','simp only [show decide (1 ≤ q.n) = false by simp [hn],Bool.false_and]')],
 'FiniteGuards.lean':[('(tail : ∀ (hs : done maskBody','(tail : ∀ (_hs : done maskBody'),('(ht : done maskBody [maskVal q.T,.nat q.n] Edges.yes)\n      (hp','(_ht : done maskBody [maskVal q.T,.nat q.n] Edges.yes)\n      (_hp'),('simp [Input.markS,ss,List.getElem?_eq_getElem hss]','simp [Input.markS,List.getElem?_eq_getElem hss]'),('simp [Input.markT,tt,List.getElem?_eq_getElem htt]','simp [Input.markT,List.getElem?_eq_getElem htt]')],
}.items():
 items.append(edit(shortest+name,lambda s:replace_all(s,pairs)))

items.append(edit('README.md',lambda s: s.replace('## What is only compared',(d/'README-ADDITION.md').read_text()+'\n## What is only compared').replace("it also finds the seven definitions of `Programs/Edges.lean` in the shelf's own document","it also finds the seven definitions of `Programs/Edges.lean` and the whole resolved program against the shelf's own document")))
items.append(edit('THEOREMS.md',lambda s:s.replace('Not proved: anything about the rest of program 09, and what happens on a list with an entry of another shape.','Not proved by this edge-loop theorem: the rest of program 09, or what happens on a list with an entry of another shape.\n\n'+(d/'THEOREMS-ADDITION.md').read_text().strip())))
audit=(d/'ShelfFull.lean').read_text();body=audit[audit.index('-- Compare the complete'):]
items.append(edit('checks/Audit.lean',lambda s:s.replace('def named : List Name := [','def named : List Name := [`LoomE3.ShortestShelf.shelfShortestRun, ',1).replace('if (`LoomE3).isPrefixOf name then','if (`LoomE3).isPrefixOf name || (`CertifiedWalk).isPrefixOf name then')+'\n'+body))
if len(sys.argv)>1 and sys.argv[1]=='--bridge':
 p='LoomE3/Programs/Shortest/ConverseGuards.lean'
 new=(d/'ConverseGuards.lean').read_text()
 (root/p).write_text(new)
 items.append((p,'',new))
 items.append(edit('LoomE3.lean',lambda s:s+'import LoomE3.Programs.Shortest.ConverseGuards\n'))
with (d/'PATCH-03-integration.patch').open('w') as out:
 for rel,old,new in items:
  path='reference/lean/E3/'+rel
  out.write('diff --git a/'+path+' b/'+path+'\n')
  if not old:out.write('new file mode 100644\n')
  out.writelines(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+path if old else '/dev/null',tofile='b/'+path))
