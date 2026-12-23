import json
G=[[1,1,1,0,0,0,0],[1,0,0,1,1,0,0],[0,1,0,1,0,1,0],[1,1,0,1,0,0,1]]
H=[[(j>>i)&1 for j in range(1,8)] for i in (2,1,0)]
W=[[0]*7]
for g in G:W+= [[a^b for a,b in zip(w,g)] for w in W]
w=[[1,0,0,0],G[0]]
S=[[[],0,0]]+[[[i],i+1,i+1] for i in range(7)]
ev=[H,1,1,S,list(range(8))]
bad=json.loads(json.dumps(ev));bad[3][2][1]=1
print(json.dumps([dict(name='hamming-plain',input=[7,G,3,0,w,W],expected=0),dict(name='hamming-strong',input=[7,G,3,2,w,ev],expected=2),dict(name='hamming-false-distance',input=[7,G,4,0,w,W],expected=None),dict(name='hamming-too-large',input=[7,G,4,1,w,[]],expected=1),dict(name='hamming-false-syndrome',input=[7,G,3,2,w,bad],expected=None),dict(name='rank0',input=[7,[[0]*7],0,3,[],[]],expected=3)],indent=2))
