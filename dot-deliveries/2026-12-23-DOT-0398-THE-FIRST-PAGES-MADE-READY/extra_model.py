from example_model import *
with open(P/'EXTRA-MODEL.jsonl','w') as f:
 for key,w,c,exp,paid in [('sub',40,5,{'result':3},[35,2]),('sub-work',34,5,{'stop':{'axis':'work'}},[3,0]),('sub-construction',35,1,{'stop':{'axis':'construction'}},[3,0])]:
  d=load('first.json');d['program']['definitions']['main']['sites']['sum'][1]='sub';d['grant']={'W':w,'C':c};m=M(d);r=m.run();print(json.dumps(dict(key=key,result=r,paid=[m.w,m.c],expected=exp,expected_paid=paid,exact=r==exp and [m.w,m.c]==paid),ensure_ascii=False),file=f)
 d=load('first.json');d['program']['definitions']['main']={'parameters':['x'],'root':'sum','sites':{'sum':['tuple',['a','b']],'a':['tuple',[]],'b':['tuple',[]]}}
 m=M(d);r=m.run();exp={'result':'⟨⟨⟩,⟨⟩⟩'};p=[8,5]
 print(json.dumps(dict(key='equal-empty-fresh-formations',result=r,paid=[m.w,m.c],expected=exp,expected_paid=p,formed=m.formed,exact=r==exp and [m.w,m.c]==p and [t[2] for t in m.formed]==[1,2,3]),ensure_ascii=False),file=f)
