import sys; sys.path.insert(0, sys.argv[1])
from texts import *
def j(title, steps, names=("L.wrong",)): print("##", title, "=>", judge(made(steps), names)[-420:], flush=True)
F=("I", 1, ("L.F", pi(sort(1), sort(1)), [("L.F.mk", pi(sort(1), pi(pi(v(0),FALSE), app(c("L.F"), v(1)))))]))
NN=("I", 0, ("L.N", sort(1), [("L.N.mk", pi(app(c("L.F"), c("L.N")), c("L.N")))]))
X=("I", 1, ("L.X", pi(sort(1), sort(1)), [("L.X.nil", pi(sort(1), app(c("L.X"),v(0)))),("L.X.mk", pi(sort(1), pi(v(0), app(c("L.X"), v(1)))))]))
XN="_nested.L.X_1"
def M(field): return ("I", 0, ("L.M", sort(1), [("L.M.mk", pi(app(c("L.X"), c("L.M")), pi(field, c("L.M"))))]))
C={
"neg":[F,NN,IFF],
"neg-taken":[F,("D","_nested.L.F_1",sort(1),NAT),NN,IFF],
"neg-taken-ctor":[F,("D","_nested.L.F_1.mk",NAT,lit(0)),NN,IFF],
# Y unfolds to the taken name: what does the kernel think of the member's field?
"through":[X,("D",XN,sort(1),NAT),("D","L.Y",sort(1),c(XN)),M(c("L.Y")),IFF],
"through-neg":[X,("D",XN,sort(1),NAT),("D","L.Y",sort(1),pi(c(XN),FALSE)),M(c("L.Y")),IFF],
"through-value":[X,("D",XN,sort(1),NAT),("D","L.Y",sort(1),c(XN)),("I",1,("L.G",pi(sort(1),pi(c("L.Y"),sort(1))),[("L.G.mk",pi(sort(1),app(c("L.G"),v(0),lit(0))))])),("I", 0, ("L.M", sort(1), [("L.M.mk", pi(app(c("L.X"), c("L.M")), pi(eq(c("L.Y"),lit(0),lit(0)), c("L.M"))))])),IFF],
}
for k in sys.argv[2:] or C: j(k,C[k])
