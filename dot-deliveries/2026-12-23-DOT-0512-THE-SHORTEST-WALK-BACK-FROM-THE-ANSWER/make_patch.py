# Construct additive patch from bound previous proof files plus this packet, rewriting imports to repository modules.
import pathlib,re,sys,difflib
q=pathlib.Path(sys.argv[1])
order=[('0496',['WalkMath','ShortestShelf','Helpers','Join']),('0500',['FiniteLoop','MaskLocal','JoinR1']),('0505',['LocalEdge','WalkInvariant','JoinR2']),('0508',['WalkLoop','Fields']),('0512',['OuterGuards','ArrayGuards','FiniteGuards','ShelfSound'])]
names={f for _,fs in order for f in fs}
prefix='LoomE3.Programs.Shortest.'
chunks=[]
for num,names2 in order:
 d=(q/'delivery') if num=='0512' else next((q/'inputs/dot-deliveries').glob('*DOT-'+num+'-*'))
 for f in names2:
  path=d/(f+'.lean')
  s=path.read_text()
  s=re.sub(r'^import ([A-Za-z][A-Za-z0-9]*)$',lambda m:'import '+prefix+m[1] if m[1] in names else m[0],s,flags=re.M)
  out=q/'patchsrc/reference/lean/E3/LoomE3/Programs/Shortest'/(f+'.lean')
  out.parent.mkdir(parents=True,exist_ok=True);out.write_text(s)
  name=str(out.relative_to(q/'patchsrc'))
  chunks.append('diff --git a/'+name+' b/'+name+'\nnew file mode 100644\n'+''.join(difflib.unified_diff([],s.splitlines(keepends=True),fromfile='/dev/null',tofile='b/'+name)))
# Keep standalone import; append aggregator import to library.
r='reference/lean/E3/LoomE3.lean'
old=(q/'inputs'/r).read_text()
new=old+'import '+prefix+'ShelfSound\n'
chunks.append('diff --git a/'+r+' b/'+r+'\n'+''.join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/'+r,tofile='b/'+r)))
# split at file boundaries
out=[]; cur=''
for c in chunks:
 if len((cur+c).encode())>80000:
  out.append(cur);cur=''
 cur+=c
if cur:out.append(cur)
for i,s in enumerate(out,1):(q/'delivery'/f'PATCH-{i:02d}.patch').write_text(s)
print([(i+1,len(s.encode())) for i,s in enumerate(out)])
