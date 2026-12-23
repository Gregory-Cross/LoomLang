"""First derivation. Explicit human-derived ordered event tape, independent of doc evaluation.
Every paid ordinal and balance follows by summation over these written tariffs.
Input refs are written, not inferred by interpreter. P=pool; #k=Formed; Z=canonical zero; N=none.
Structural lines carry explicit facts; all wire placement remains open where pages only specify logical content.
"""
A={}
def ev(site,row,w,c,result,ops=(),status="paid",activation=1,visit=1,interned=None):
 return dict(site=site,row=row,request=[w,c],result=result,operands=list(ops),status=status,activation=activation,visit=visit,interned=interned)
def read(site,v,act=1,local=False):
 return ev(site,"local.read" if local else "literal.read",1,0,v,activation=act)
def entry():return ev("d.entry","top.entry",1,0,"x")
def st(kind,site,**kw):return dict(structure=kind,site=site,**kw)
A[1]=[entry()]
for s,op,x,y,w,c,z,h in [
 ('a','add.natural','x','one',28,2,'three',True),('b','add.natural','x','x',29,3,'#1',False),
 ('c','sub.natural','one','x',26,1,'Z',True),('u','compare.same-width','x','three',28,2,'#2',False),
 ('v','compare.different-width','one','x',23,2,'#2',True),('w','compare.same-width','x','x',28,2,'#3',False)]:
 A[1]+=[read('d.'+s+'l',x),read('d.'+s+'r',y),ev('d.'+s,op,w,c,z,[x,y],interned=h)]
A[1]+=[ev("d.r","tuple.form",16,7,"#4",["three","#1","Z","#2","#2","#3"],interned=False)]
A[2]=[entry()]
for s,op,x,y,w,c,z,h in [
 ('a','get.inside','t','Z',3,0,'one',None),('b','get.outside','t','three',4,0,'N',None),
 ('c','get.wrong-kind','x','Z',4,0,'N',None),('d','length.tuple','t',None,3,2,'x',True),
 ('e','length.wrong-kind','x',None,3,0,'N',None),('f','add.wrong-kind','t','x',4,0,'N',None),
 ('h','sub.wrong-kind','t','x',4,0,'N',None),('i','compare.wrong-kind','t','x',4,0,'N',None),
 ('j','tuple.form','one','x',6,3,'t',True),('k','tuple.form','Z','x',6,3,'#1',False),
 ('m','tuple.form','Z','x',6,3,'#1',True)]:
 A[2]+=[read('d.'+s+'l',x)]
 if y is not None:A[2]+=[read('d.'+s+'r',y)]
 A[2]+=[ev('d.'+s,op,w,c,z,[x] if y is None else [x,y],interned=h)]
A[2]+=[ev('d.r','tuple.form',24,12,'#2',['one','N','N','x','N','N','N','N','t','#1','#1'],interned=False)]
A[3]=[entry(),
 st("analysis-enter","d.a",activation=1,visit=1),read("d.al","c0"),st("analysis-select","d.a",activation=1,visit=1,subject="c0",choice="c",selection="branch",position=1,binding="d.a.b1",value="x"),read("d.ab","x",local=True),
 st("analysis-enter","d.b",activation=1,visit=1),read("d.bl","c1"),st("analysis-select","d.b",activation=1,visit=1,subject="c1",choice="c",selection="else",position=None,binding=None,value=None),read("d.be","one"),
 st("analysis-enter","d.c",activation=1,visit=1),read("d.cl","x"),st("analysis-select","d.c",activation=1,visit=1,subject="x",choice="c",selection="outside",position=None,binding=None,value="N"),
 read("d.zl","c0"),ev("d.z","call.ordinary",1,0,None,["c0"]),
 st("rule-selection","d.z",activation=2,visit=1,arguments=["c0"],target="f",selection=1,attempts=[False,True],bindings={"f.r1.v":"x"}),
 read("f.old","x",act=2,local=True),ev("f.new","case.form",4,2,"c1",["x"],activation=2,interned=True),
 ev("f.again","call.ordinary",1,0,None,["c1"],activation=2),
 st("rule-selection","f.again",activation=3,visit=1,arguments=["c1"],target="f",selection=0,attempts=[True],bindings={"f.r0.v":"x"}),
 read("f.v","x",act=3,local=True),st("let-extension","d.y",activation=1,binding="d.y",value="x"),
 read("d.yr","x",local=True),ev("d.r","tuple.form",11,5,"#1",["x","one","N","x"],interned=False)]
A[4]=[entry(),st("analysis-enter","d.a",activation=1,visit=1),read("d.x","x",local=True),ev("d.call","call.ordinary",1,0,None,["x"]),st("rule-selection","d.call",activation=2,visit=1,arguments=["x"],target="f",selection="unmatched",attempts=[False],bindings={})]
A[5]=[entry(),read("d.one","one"),read("d.x","x",local=True),ev("d.call","call.ordinary",1,0,None,["x"],status="work"),st("rule-selection","d.call",activation=1,visit=1,arguments=["x"],target="f",selection="unreached",attempts=[],bindings={})]
A[6]=[entry(),st("analysis-enter","d.a",activation=1,visit=1),st("analysis-enter","d.i",activation=1,visit=1),ev("d.x","local.read",1,0,None,status="work"),st("analysis-subject-cut","d.i",activation=1,visit=1),st("analysis-subject-cut","d.a",activation=1,visit=1)]
A[7]=[entry(),read("d.a","one"),read("d.b","x"),ev("d.r","add.natural",28,"OPEN",None,["one","x"],status="work")]
A[8]=[entry(),read("d.a","three"),read("d.b","one"),ev("d.r","sub.natural",27,2,None,["three","one"],status="construction")]
A[9]=[entry(),read("d.a","x"),read("d.b","one"),ev("d.r","tuple.form",6,3,None,["x","one"],status="work")]
A[10]=[entry(),read("d.x","x",local=True),ev("d.r","case.form",4,2,None,["x"],status="construction")]
A[11]=[entry(),read("d.a","x"),read("d.b","three"),ev("d.r","compare.same-width",28,2,None,["x","three"],status="construction")]
A[12]=[]
grant={1:[300,100],2:[300,100],3:[300,100],4:[20,10],5:[3,10],6:[1,10],7:[30,2],8:[40,1],9:[4,1],10:[20,1],11:[40,1],12:[20,None]}
# Independent terminal renderings (PI projection clause and E3-e). 
terminal={1:{"result":"⟨3,4,0,order.0(⟨⟩),order.0(⟨⟩),order.1(⟨⟩)⟩"},
2:{"result":"⟨1,option.0(⟨⟩),option.0(⟨⟩),2,option.0(⟨⟩),option.0(⟨⟩),option.0(⟨⟩),option.0(⟨⟩),⟨1,2⟩,⟨0,2⟩,⟨0,2⟩⟩"},
3:{"result":"⟨2,1,option.0(⟨⟩),2⟩"},4:{"failure":{"held":[],"payload":{"definition":"f","arguments":[2]}}},
5:{"stop":{"axis":"work"}},6:{"stop":{"axis":"work"}},7:{"stop":{"axis":"work"}},8:{"stop":{"axis":"construction"}},9:{"stop":{"axis":"work"}},10:{"stop":{"axis":"construction"}},11:{"stop":{"axis":"construction"}},12:{"pre-entry":"missing-required-grant"}}
# Add ledger arithmetic from the explicit tape rather than the AST.
def derive(i):
 w,c=grant[i];prefix=0;paid=[0,0];lines=[]
 for r in A[i]:
  r=dict(r)
  if "row" in r:
   r.update(before=[w,c],committed_prefix=prefix)
   if r["status"]=="paid":
    dw,dc=r["request"];w-=dw;c-=dc;prefix+=1;paid=[paid[0]+dw,paid[1]+dc]
   else:dw,dc=0,0
   r.update(event_debit=[dw,dc],after=[w,c],committed_pair=paid[:])
  lines.append(r)
 return lines,terminal[i]
