"""Compare public signatures and recurrence definitions of bound 0495 and postimage."""
import re,sys,pathlib
old,new=map(lambda s:pathlib.Path(s).read_text(),sys.argv[1:3])
def get(s,n):
 m=re.search(r'^(?:theorem|def|structure) '+n+r'\b[\s\S]*?(?=^(?:(?:private )?(?:theorem|def|structure)|#print|end|--|/--)\b|\Z)',s,re.M)
 assert m,n
 return m[0]
def compact(x):return re.sub(r'\s+','',x)
for n in ['State','start','next','state','floorBound','hit','invariant']:
 assert compact(get(old,n))==compact(get(new,n)),n
for n,m in [('smallest','firstHit_minimal'),('loopInvariant','loopInvariant'),('solutionIndex','solutionIndex'),('advanceGuards','advanceGuards'),('hitOfSolution','hitOfSolution')]:
 a=get(old,n).split(':= by')[0].replace('theorem '+n,'theorem '+m)
 b=get(new,m).split(':= by')[0]
 assert compact(a)==compact(b),(n,a,b)
print('7 definitions and 5 theorem statements identical modulo main name/whitespace')
