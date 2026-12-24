import json,os,subprocess,sys,math
S=os.environ["S"]; X=S+"/full/examples"
def fac(m):
    r=[];p=2
    while p*p<=m:
        k=0
        while m%p==0: m//=p;k+=1
        if k: r.append((p,k))
        p+=1
    if m>1: r.append((m,1))
    return r
def proof(n):
    if n==2: return {"leaf":True}
    f=fac(n-1); g=next(g for g in range(2,n) if all(pow(g,(n-1)//q,n)!=1 for q,_ in f))
    return {"g":g,"factors":[{"q":q,"k":k,"t":(n-1)//q**(k if MODE else 1),"proof":proof(q)} for q,k in f]}
for MODE in (1,0):
    json.dump({"data":{"question":{"n":100003,"claim":"prime"},"evidence":{"proof":proof(100003)}},"grant":{"W":10**9,"C":10**9}},open(S+f"/in08-{MODE}.json","w"))
json.dump({"data":5000,"grant":{"W":10**9,"C":10**9}},open(S+"/in19.json","w"))
