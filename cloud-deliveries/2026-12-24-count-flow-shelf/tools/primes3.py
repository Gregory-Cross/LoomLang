"""Rivals and variants for A, written with loomkit (own programs).
usage: primes3.py EVALUATOR OUT.jsonl NAME:N[,N...] ..."""
import json, sys
from loomkit import Case, program, start, run
g=lambda x,i:("get",x,i); call=lambda *a:("call",*a)
c1=lambda x:("cells",1,x); c2=lambda x:("cells",2,x); END=("cells",0)
m1=lambda x:("mk","cells",1,x); m2=lambda x:("mk","cells",2,x); NIL=("lit",Case("cells",0,()))
lt=lambda a,b,y,n:("of",("compare",a,b),"order",{0:y},n)            # a < b ? y : n
# Edition 3. One cell for each odd number 3, 5, 7, ... below n: cells.1 stands, cells.2 struck. A rule takes a cell off for nothing.
CELLS3=program({
 "count":(["n"],("of",("compare","n",2),"order",{2:call("sieve",g(call("row",("sub","n",2),2,m1(NIL)),1),m1(m1(NIL)),9,12,"n",1)},0)),
 # row(k, s, u): u holds s/2 cells; gives <what is left of k, k div 2 cells>
 "row":(["k","s","u"],lt("k","s",("tup","k",NIL),
        ("let","r",call("row","k",("add","s","s"),call("put","u","u")),
          lt(g("r",0),"s","r",("tup",("sub",g("r",0),"s"),call("put","u",g("r",1))))))),
 "put":[([c1("u"),"a"],call("put","u",m1("a"))),(["u","a"],"a")],
 # first cell is p; q holds p-1 cells; sq = p*p, d = 4p to the next square less 4
 "sieve":(["cs","q","sq","d","n"  ,"c"],lt("sq","n",call("turn","cs","q","sq","d","n","c"),call("total","cs","c"))),
 "turn":[([c1("r"),"q","sq","d","n","c"],call("sieve",call("strike","r","q","q",NIL),m1(m1("q")),("add","sq",("add","d",4)),("add","d",8),"n",("add","c",1))),
         ([c2("r"),"q","sq","d","n","c"],call("sieve","r",m1(m1("q")),("add","sq",("add","d",4)),("add","d",8),"n","c")),
         (["r","q","sq","d","n","c"],"c")],
 "strike":[([c1("r"),c1("t"),"q","a"],call("strike","r","t","q",m1("a"))),([c2("r"),c1("t"),"q","a"],call("strike","r","t","q",m2("a"))),
           ([c1("r"),"t","q","a"],call("strike","r","q","q",m2("a"))),([c2("r"),"t","q","a"],call("strike","r","q","q",m2("a"))),
           (["r","t","q","a"],call("back","a",NIL))],
 "back":[([c1("a"),"b"],call("back","a",m1("b"))),([c2("a"),"b"],call("back","a",m2("b"))),(["a","b"],"b")],
 "total":[([c1("r"),"c"],call("total","r",("add","c",1))),([c2("r"),"c"],call("total","r","c")),(["r","c"],"c")],
},{"cells":3},entry="count")
# Edition 4 variants of A.
REPEAT=(["v","span","n"],lt("span","n",call("repeat",("or","v",("shl","v","span")),("add","span","span"),"n"),"v"))
FOLD=(["a","h","n"],lt("h","n",("let","m",call("repeat",("sub",("shl",1,"h"),1),("add","h","h"),"n"),
        call("fold",("add",("and","a","m"),("and",("shr","a","h"),"m")),("add","h","h"),"n")),"a"))
MAIN=(["n"],("of",("compare","n",2),"order",{2:call("fold",call("sieve",2,"n",("sub",("shl",1,"n"),4)),1,"n")},0))
STRIKE=(["p","n","a"],("xor","a",("and","a",call("repeat",("shl",1,("mul","p","p")),"p","n"))))
# every: A's plan, every p, no helpers, one mask from p*p on
EVERY=program({"count":MAIN,"sieve":(["p","n","a"],lt(("mul","p","p"),"n",call("sieve",("add","p",1),"n",call("strike","p","n","a")),"a")),
 "strike":STRIKE,"repeat":REPEAT,"fold":FOLD},{},entry="count")
# primes: strikes only for a p that still stands
PRIMES=program({"count":MAIN,"sieve":(["p","n","a"],lt(("mul","p","p"),"n",call("sieve",("add","p",1),"n",("of",("compare",("and","a",("shl",1,"p")),0),"order",{1:"a"},call("strike","p","n","a"))),"a")),
 "strike":STRIKE,"repeat":REPEAT,"fold":FOLD},{},entry="count")
# odd: bit i stands for 2i+1; bit 0 (the number 1) counts for the prime 2. h = number of odd numbers below n
ODD_MAIN=(["n"],("of",("compare","n",2),"order",{2:("let","h",("shr","n",1),call("fold",call("sieve",3,"n","h",("sub",("shl",1,"h"),1)),1,"h")),1:0,0:0},("lit",Case("truth",0,()))))
ODD=program({"count":ODD_MAIN,
 "sieve":(["p","n","h","a"],lt(("mul","p","p"),"n",call("sieve",("add","p",2),"n","h",("of",("compare",("and","a",("shl",1,("shr","p",1))),0),"order",{1:"a"},call("strike","p","h","a"))),"a")),
 "strike":(["p","n","a"],("xor","a",("and","a",call("repeat",("shl",1,("shr",("mul","p","p"),1)),"p","n")))),"repeat":REPEAT,"fold":FOLD},{},entry="count")
# school: the sieve as taught. Only a p that still stands strikes, from p*p on; the row of multiples is made from bit 0 and then moved up.
MOVED=lambda sq:("xor","a",("and","a",("shl",call("repeat",1,"p",("sub","n",sq)),sq)))
SCHOOL=program({"count":MAIN,"sieve":(["p","n","a"],("let","sq",("mul","p","p"),lt("sq","n",call("sieve",("add","p",1),"n",("of",("compare",("and","a",("shl",1,"p")),0),"order",{1:"a"},call("strike","p","sq","n","a"))),"a"))),
 "strike":(["p","sq","n","a"],MOVED("sq")),"repeat":REPEAT,"fold":FOLD},{},entry="count")
ODD2=program({"count":ODD_MAIN,"sieve":(["p","n","h","a"],("let","sq",("mul","p","p"),lt("sq","n",call("sieve",("add","p",2),"n","h",("of",("compare",("and","a",("shl",1,("shr","p",1))),0),"order",{1:"a"},call("strike","p",("shr","sq",1),"h","a"))),"a"))),
 "strike":(["p","sq","n","a"],MOVED("sq")),"repeat":REPEAT,"fold":FOLD},{},entry="count")
A=lambda f:json.load(open(f))
import pathlib
IN=pathlib.Path(__file__).resolve().parent.parent/"in/A/measurement"
def fix(d): d=dict(d); d["declarations"]=dict(d["declarations"]) if d["declarations"] else []; return d
ALL={"school":(SCHOOL,"a4-pair"),"odd2":(ODD2,"a4-pair"),"cells3":(CELLS3,"a3b-pair"),"every":(EVERY,"a4-pair"),"primes":(PRIMES,"a4-pair"),"odd":(ODD,"a4-pair"),"A":(A(IN/"program.json"),"a4-pair"),"trial":(A(IN/"trial.json"),"a4-pair")}
def pi(n):
    s=bytearray([1])*n
    for i in range(min(2,n)):s[i]=0
    for p in range(2,n):
        if p*p>=n:break
        if s[p]:s[p*p::p]=bytes(len(range(p*p,n,p)))
    return sum(s)
def go(name,n,ev,sec=110):
    P,prof=ALL[name]
    P=dict(P);P["pool"]=dict(P["pool"])
    d=P["program"]["definitions"][P["program"]["entry"]]
    r=run(ev,start(P,n,prof,name=f"{name}-{n}"),sec);r.update(program=name,N=n,right=r["answer"]==pi(n));return r
if __name__=="__main__":
    ev,out=sys.argv[1:3]
    for x in sys.argv[3:]:
        name,ns=x.split(":")
        for n in ns.split(","):
            r=go(name,int(n),ev);print(json.dumps(r),flush=True)
            open(out,"a").write(json.dumps(r)+"\n")
