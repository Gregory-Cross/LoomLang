import json,fcntl,pathlib,resource,copy
from draw import panel
from marked_model import Marked
from replay import native
from notation import inverse
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
_,_,d=list(panel())[6]
z=copy.deepcopy(d);f=z['program']['definitions']['main'];sites=f['sites']
j=0
while 'l'+str(j) in sites:j+=1
n=j
for j in range(1,n):sites['val'+str(j)][2][0]='val'+str(j-1)
for j in range(n):del sites['l'+str(j)]
for j in range(1,n):del sites['x'+str(j)]
del sites['out'];f['root']='val'+str(n-1);z['start']='6-inline'
out=[]
for name,q in [('original',d),('inline',z)]:
 for arm in ('scope','last'):
  m=Marked(q,arm=='last');r=m.run()
  with pathlib.Path('../../loom-workshop-r5/build.lock').open('rb') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);actual=native(pathlib.Path('../../q0378/'+arm+'/build/evaluator').resolve(),q,r)
  out.append({'name':name,'arm':arm,'start':q,'peak':r['peak'],'paid':r['paid'],'value':r['value'],'peak_detail':m.peaks[-1],'native':actual})
print(json.dumps(out,ensure_ascii=False,indent=2))
