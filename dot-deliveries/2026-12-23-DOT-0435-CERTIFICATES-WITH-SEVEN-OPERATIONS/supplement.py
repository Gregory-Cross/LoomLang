import run as R,checker as S,sys,resource,json,copy,hashlib,time
sys.setrecursionlimit(30000);resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
D=R.D
def poly64():
 u=[(9*i+7)%256 for i in range(64)];v=[(i*i+3)%256 for i in range(64)]
 w=[sum(u[i]*v[k-i]for i in range(64)if 0<=k-i<64)for k in range(127)]
 return[u,v,w]
def independent(kind,d):
 if kind=='matrix':
  a,b,c,bp=d
  return int(bp==list(map(R.pack,b))and all(c[i][j]==sum(a[i][k]*b[k][j] for k in range(64))for i in range(64)for j in range(64)))
 u,v,w=d
 return int(all(w[k]==sum(u[i]*v[k-i]for i in range(64)if 0<=k-i<64)for k in range(127)))
with (D/'SUPPLEMENT.jsonl').open('w',buffering=1)as out:
 for name,kind,good in [('matrix64','matrix',R.matrix(64)),('poly63','poly',poly64())]:
  bad=copy.deepcopy(good)
  if kind=='matrix':bad[2][-1][-1]+=1
  else:bad[2][-1]+=1
  for sig,d,e in [('',good,1),('-wrong',bad,0)]:
   assert independent(kind,d)==e
   p=S.Program('a4-pair')
   if kind=='matrix':p.matrix(64)
   else:
    p.packs();a=S.V('a');u,v,w=(S.G(a,S.L(i))for i in range(3))
    p.d('entrypoint','a',S.All(S.C('bounded',u,S.L(64),S.L(256)),S.C('bounded',v,S.L(64),S.L(256)),S.C('bounded',w,S.L(127),S.L(2**22)),S.Eq(S.C('pack',w),p.m(S.C('pack',u),S.C('pack',v)))))
   doc=p.document(d,name+sig+'-a4-pair')
   z=S.Model(doc).run();z.update(name=name+sig,profile='a4-pair',expected=e,match=z['status']=='RETURN'and z['result']==e)
   if z['status']=='RETURN':
    assert z['match'];doc['grant']={'W':z['W'],'C':z['C']}
   raw=S.enc(doc);(D/'starts'/(doc['start']+'.json')).write_bytes(raw);z.update(start_sha256=hashlib.sha256(raw).hexdigest(),start_bytes=len(raw))
   out.write(S.enc(z).decode());print(z['name'],z['status'],z['W'],z['C'],z['events'],z['elapsed_s'],flush=True)
