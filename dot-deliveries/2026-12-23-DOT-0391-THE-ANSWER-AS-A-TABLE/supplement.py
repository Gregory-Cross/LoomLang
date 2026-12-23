import json,sys,math
from pathlib import Path
from answer import *
D=Path(sys.argv[1])
nodes=[['n','1'],['n','2'],['n','9'],['t',[0,1]],['t',[0,2]],['t',[3,3,4]]]
a=canonical(nodes,[5]);out=[]
for path,want in [([0,0],'1'),([1,1],'2'),([2,0],'1'),([2,1],'9')]:
 j=part(a,0,path);s=expand(['A1',a[1],a[2],[j]]).decode();assert s==want
 out.append({'path':path,'row':j,'value':s})
bad=[]
for label,fn in [('invalid path',lambda:part(a,0,[3,0])),('natural child',lambda:part(a,0,[0,0,0])),('invalid root',lambda:part(a,1,[])),('physical cycle',lambda:canonical([['t',[0]]],[0])),('dangling physical child',lambda:canonical([['t',[1]]],[0]))]:
 try:fn();raise AssertionError(label)
 except ValueError as e:bad.append({'name':label,'status':'REFUSE','reason':str(e)})
rows=[]
for d in (10,100,1000,10000):
 j=(d+2).bit_length()**2
 # Chain natural row 1 plus d tuple rows each j copies of earlier row.
 # Exact L=16 + natural9 + d row-separators + sum tuple rows + root digits.
 l=16+9+d+sum(8+j*len(str(i))+j-1 for i in range(d))+len(str(d))
 C_tuple=d*(j+1);N=d+1;B=C_tuple+1
 rows.append({'d':d,'j':j,'table_bytes':l,'tuple_C':C_tuple,'B':B,'rows':N,'ratio_to_B_log10_B':l/(B*math.log10(B))})
(D/'SUPPLEMENT.json').write_text(json.dumps({'table':a,'long':expand(a).decode(),'paths':out,'refusals':bad,'growth_tuple_only':rows},ensure_ascii=False,indent=1)+'\n')
