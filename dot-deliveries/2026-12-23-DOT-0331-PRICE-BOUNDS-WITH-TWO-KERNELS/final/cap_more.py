from guard_io import *
from campaign import Build
from model_run import make
from proposer import build_a,build_b
# Benign aggregate call of 2000 distinct paid local reads; result irrelevant, cap first.
B=Build();B.add("f",["p"+str(i) for i in range(2000)])
B.root("f",B.loc("f","f.p0"))
root=B.s("main",["call","f",[B.loc("main","main.p") for _ in range(2000)]])
B.root("main",root);d=B.doc("wide-call",1);raw=compact(d)
for n,fn in (("A",build_a),("B",build_b)):
 c,e=make(fn,raw);assert c is None and e.startswith("UNKNOWN"),(n,e);print("wide-call",n,e)
# Many repeated long valid strings count by occurrences of their serialized text.
try:tree(tuple(["a"*20000]*32),LIMIT_VALUE)
except Cap as e:print("repeat text cap",e)
else:raise AssertionError
try:tree((1<<1024,))
except Cap as e:print("wide natural cap",e)
else:raise AssertionError
