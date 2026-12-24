# use work_relax.py state without printing table
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
 import work_relax as w
def final(t,b):
 rows=[]
 if w.length(t)<=b:rows.append(('len',t,w.length(t)))
 for a,c in w.d.items():
  for e,f in w.d.items():
   for op,v in [('+',a+e),('-',max(0,a-e))]:
    if v!=t or t in(a,e):continue
    k=max(c,f)+w.ar(a,e,op)+1
    if k<=b:rows.append((op,a,e,k))
 return rows
for n in range(17,50):
 if n not in w.u or 2*n not in w.u:continue
 lo=w.d[n]+2;hi=w.u[n];hi2=w.u[2*n];delta=w.ar(n,n,'+')+2
 if lo==hi and hi2==hi+delta:
  b=hi2-3;f=final(2*n,b);g=final(n,hi-2)
  print(n,hi,hi2,'candidate finals',f,'prefix finals',g)
