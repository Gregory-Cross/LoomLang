"""How the two comparers judge a run that broke off. Run in compiler/m2/development of a tree with patches 1 to 9: python3 -B .../comparers.py"""
import sys; sys.path.insert(0,"."); import stream_compare_test as t, a1_compare
case=t.KEPT["45 divided by 6"]; L=case.lines; w=b"".join(L)
def show(n,img,code):
    g=t.verdict(case,w,img,(0,code)); print(n,"exit",code,"->",g["conclusion"], g["first"] and (g["first"]["kind"],g["first"]["not_counted"]), "partial" in g, g.get("errors"))
bad=L[1].replace(b'"visit":1',b'"visit":7')
for c in (0,2,3,1):
    show("whole wrong line, nothing after",L[0]+bad,c)
    show("whole wrong line, one more after",L[0]+bad+L[2],c)
    show("cut last line, a true beginning",L[0]+L[1][:50],c)
    show("cut last line, other bytes",L[0]+b"nonsense",c)
ref=w
for n,o in (("cut, other bytes",L[0]+b"nonsense"),("cut, true beginning",L[0]+L[1][:50]),("whole wrong line",L[0]+bad)):
    k,e=a1_compare.prefix(o,ref); print("a1_compare.violation:",n,a1_compare.violation(o,e,ref))
