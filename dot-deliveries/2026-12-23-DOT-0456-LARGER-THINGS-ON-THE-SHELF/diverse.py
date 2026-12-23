from trial import *
def sample(i,k,rng):
 wrong=bool(rng.getrandbits(1))
 if i==0:
    n=rng.choice([3,5,7,11,13,17,19,23,29,31,37,41,43])
    x=make(i,n);p=x['data']['evidence']['proof'];fs=factor(n-1)
    p['g']=rng.choice([g for g in range(2,n)if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,_ in fs)])
    rng.shuffle(p['factors'])
    if wrong:p['factors'][0]['t']+=rng.randint(1,9)
 elif i==1:
    n=rng.randint(2,6);x=make(i,n);q=x['data']['question'];e=x['data']['evidence'];acc=0
    for row in q['edges']:row[2]=rng.randrange(8)
    for j,row in enumerate(q['edges']):acc+=row[2];e['P'][j+1]=acc
    q['distance']=acc
    if wrong:e['P'][-1]+=rng.randint(1,9)
 elif i==2:
    n=rng.randint(1,12);x=make(i,n)
    if wrong:x['data']['question']['x']+=rng.randint(1,30)
 elif i==3:
    n=rng.randint(3,7);x=make(i,n);q=x['data']['question'];e=x['data']['evidence'];perm=list(range(n));rng.shuffle(perm)
    q['edges']=[[perm[u],perm[v]]for u,v in q['edges']]
    rot=e['rotations'];forst=e['forest'];r=[None]*n;f=[None]*n
    for j in range(n):r[perm[j]]=rot[j];f[perm[j]]=[perm[forst[j][0]],*forst[j][1:]]
    e['rotations']=r;e['forest']=f
    for d in e['darts']:d[0]=perm[d[0]]
    if wrong:e['darts'][rng.randrange(2*n)][4]=2*n+rng.randrange(10)
 elif i==4:
    n=rng.randint(2,6);x=make(i,n);q=x['data']['question'];q['coefficients']=[4*rng.randrange(5)+2]+[2*rng.randrange(9)-8 for _ in range(n-1)]+[1]
    if wrong:q['coefficients'][0]=4*rng.randint(1,5)
 else:
    n=rng.randint(3,8);x=make(i,n);q=x['data']['question'];e=x['data']['evidence'];word=[rng.randrange(2)for _ in range(n)]
    if not any(word):word[0]=1
    q['G']=[word];q['d']=sum(word)+(1 if wrong else 0);e['witness']=[[1],word];e['lower']=[[0]*n,word]
 return n,wrong,x
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));rng=random.Random(4562302)
 with LOCK.open('ab')as l:
  fcntl.flock(l,fcntl.LOCK_EX)
  deadline=time.monotonic()+120
  with (D/'DIVERSE.jsonl').open('w',buffering=1)as f:
   for k in range(2000):
    if time.monotonic()>deadline:break
    i=k%6;n,bad,x=sample(i,k,rng)
    a=run_model(olds[i],i,x);b=run_model(news[i],i,x)
    same=a['status']==b['status']=='RETURN'and a['result']==b['result']
    claim_ok=same and ((a['result']==a['claim'])!=bad)
    put(f,dict(k=k,family=i+8,size=n,wrong=bad,input=x,old=a,new=b,same=same,claim_ok=claim_ok))
    if k%100==0:print(k,i,n,same,claim_ok,flush=True)
