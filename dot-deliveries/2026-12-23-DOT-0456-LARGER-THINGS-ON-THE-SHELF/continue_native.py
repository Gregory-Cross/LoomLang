from trial import *
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
 img=Q/'evaluator';assert sha(img.read_bytes())=='d5311621ce357ab00906952e09e0c74a45af2f622b37c701302774ba687881f9'
 done={(x['family']-8,x['size'],x['tag'])for x in map(json.loads,(D/'NATIVE.jsonl').open())}
 deadline=time.monotonic()+120
 with (D/'NATIVE-R1.jsonl').open('w',buffering=1)as f:
  panel=[(i,n,make(i,n))for npos in range(5) for i,n in enumerate([s[npos] for s in sizes])]
  panel += [(i,'original-'+str(j),original(i,j))for j in (1,2)for i in range(6)]
  for i,n,x in panel:
   if time.monotonic()>deadline:break
   for arm,t in [('old',olds[i]),('new',news[i])]:
    if (i,n,arm)in done:continue
    a=native(t,i,x,img,arm)
    put(f,dict(family=i+8,size=n,input=x,**a));print(i+8,n,arm,a['status'],a['record_bytes'],a['result'],flush=True)
