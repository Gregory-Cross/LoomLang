import json,pathlib
p=pathlib.Path(__file__).parent
prime=dict(question=dict(n=3,claim="prime"),evidence=dict(proof=dict(g=2,factors=[dict(q=2,k=1,t=1,proof=dict(leaf=True))])))
short=dict(question=dict(n=3,s=1,t=3,edges=[[1,2,2],[2,3,3],[1,3,6]],claim="distance",distance=5),evidence=dict(S=[1,1,1],T=[1,1,1],P=[0,2,5],path=[1,2]))
mat=dict(question=dict(m=1,n=1,A=[[3]],b=[1],claim="infeasible"),evidence=dict(y=[1],g=3,q=[1],t=0,r=1))
cases=dict(prime=prime,shortest=short,matrix=mat,**{"prime-false":dict(question=prime["question"],evidence=dict(proof=dict(leaf=True))),"shortest-wrong":dict(question=dict(short["question"],distance=4),evidence=short["evidence"]),"matrix-wrong":dict(question=dict(mat["question"],b=[3]),evidence=mat["evidence"]),"shortest-badtype":dict(question=short["question"],evidence=dict(short["evidence"],P=[0,"2",5]))})
for n,o in cases.items():(p/(n+".json")).write_text(json.dumps(o,indent=2)+"\n")
