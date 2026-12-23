from h import *
L=["local","main.p"]
S1={"r":["case_of","s","option",[[1,"b"]],"e"],"s":["case","option",0,"q"],"q":["tuple",["q1"]],"q1":L,"b":["literal","one"],"e":["tuple",["e1"]],"e1":L}
for l in (8,7): show("else, L=%d"%l,doc({"main":D("p","r",S1)},L=l))
show("stop at commit on analysis-free add J",doc({"main":D("p","r",{"r":["tuple",["x","y"]],"x":["literal","two"],"y":["literal","one"]})},pool={"pair":["tuple",["one","two"]]}))
