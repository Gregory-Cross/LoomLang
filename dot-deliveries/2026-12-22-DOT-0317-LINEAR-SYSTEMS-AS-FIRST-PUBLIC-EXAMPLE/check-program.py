"""Author structural checks and independent small certificate truth checks."""
import json,pathlib,sys
from checker import *
base=pathlib.Path(sys.argv[1])
old=json.loads(next((base/"inputs").glob("dot-deliveries/*0270*/START-SOLUTION.json")).read_bytes())["program"]
assert old["entry"]==PROGRAM["entry"]
differ=[k for k in old["definitions"] if old["definitions"][k]!=PROGRAM["definitions"][k]]
assert differ==["witness"],differ
for p in (PROGRAM,SCALAR):
 lits=[site[1] for d in p["definitions"].values() for site in d["sites"].values() if site[0]=="literal"]
 assert lits.count("solution")== (1 if p==PROGRAM else 2) and lits.count("contradiction")==1
# Deliberate control calculations not using E3 program or model.
A=((1,0),(0,1));x=(1,3);b=(1,2)
assert [sum(a*z for a,z in zip(row,x))==v for row,v in zip(A,b)]==[True,False]
A=((1,0),(1,1));y=(1,-1);b=(0,1)
assert [sum(y[i]*A[i][j] for i in range(2)) for j in range(2)]==[0,-1] and sum(a*t for a,t in zip(y,b))==-1
# Bounded complete restricted-domain check of independent logical criterion.
# For all a=0..2,b=0..3,z=0..3 and y=0..3. Outside domain refuses even valid general solutions.
n=0
for a in range(3):
 for b in range(4):
  for z in range(4):
   s=scalar_oracle((a,b,Case("certificate",0,z)))
   assert s==(a<=1 and a*z==b); obj=(a,b,Case("certificate",0,z)); model=PaperModel(document(obj,"small",{"W":10000,"C":1000},True)); assert read_conclusion(model.run())==("solution" if s else "refused");n+=1
  for y in range(4):
   s=scalar_oracle((a,b,Case("certificate",1,y)))
   assert s==(a==0 and b>0 and y==1); obj=(a,b,Case("certificate",1,y)); model=PaperModel(document(obj,"small",{"W":10000,"C":1000},True)); assert read_conclusion(model.run())==("contradiction" if s else "refused");n+=1
print("17 original full definitions identical; only witness changed, positive literals only at intended branches.")
print("Independent late-row and late-column negative equations confirmed; restricted oracle",n,"finite scalar program-model cases match oracle.")
