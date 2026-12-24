import measure as M
import sys,json
sys.path.insert(0,str(M.Q/'delivery'));import bound as B
def pc(g,q,k,t):return ('case','claim',3,0,('case','pcert',2,1,(g,((q,k,t,('case','pcert',2,0,())),))))
inputs=[((5,pc(2,2,2,2)),(5646,388)),((21,('case','claim',3,1,(3,7))),(687,42)),((65537,pc(2,2,16,32768)),(111226,6870))]
p=M.construct08()
for i,(v,g) in enumerate(inputs,1):
 f=B.bound(v);assert f==g,(f,g)
 for o in ['ordinary','linked-exact']:
  a=M.run(p,'08','reader-'+str(i),4,v,dict(zip(('W','C'),g)),o)
  a['given']=g;a['formula']=f; a['size']=B.size(v);a['sufficient']=a.get('paid') is not None and a['status']!='cut' and all(z<=x for z,x in zip(a['paid'],g))
  print(json.dumps(a),flush=True)
