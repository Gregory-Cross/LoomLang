from h import *
L=["local","main.p"]
add={"main":D("p","r",{"r":["prim","add",["a","b"]],"a":L,"b":L})}
tup={"main":D("p","r",{"r":["tuple",["a","b"]],"a":L,"b":L})}
show("9 hold stop at add",doc(add,sched=[["main","r",1],"hold"]))
show("9 commit stop at add",doc(add,sched=[["main","r",1],"commit"]))
show("9 add L=6 with hold stop",doc(add,L=6,sched=[["main","r",1],"hold"]))
show("9 add L=6 with before-quote",doc(add,L=6,sched=[["main","r",1],"before-quote"]))
show("9 entry refused L=3",doc(add,L=3))
show("9 entry W=0 L=0",doc(add,L=0,W=0))
show("10,15 add short W",doc(add,L=0+4,W=31))
show("10,15 add short C",doc(add,L=4,C=2))
show("10,15 add C=2 W=31",doc(add,L=4,C=2,W=31))
show("15 add L refusal full",doc(add,L=6),verbose=False)
show("tuple L refusal",doc(tup,L=6))
show("tuple short C,L",doc(tup,L=6,C=2))
