import sys; sys.path.insert(0, sys.argv[1])
from texts import *
import texts
K=2**32
def j(title, steps, names=("L.wrong",)):
    print("##", title, "=>", judge(made(steps), names)[:700], flush=True)
P=lambda k,extra=(): ("I", k, ("L.P", pi(sort(1), sort(1)), [("L.P.mk", pi(sort(1), pi(v(0), pi(v(1), app(c("L.P"), v(2))))))]))
mk=lambda a,b: app(c("L.P.mk"), NAT, lit(a), lit(b))
which=sys.argv[2:]
C={
"rec": [P(K+1), ("T","L.wrong",eq(NAT, app(c("L.P.rec",1,), NAT, lam(app(c("L.P"),NAT),NAT), lam(NAT,lam(NAT,v(1))), mk(3,4)), lit(3)), refl(NAT,lit(3)))],
"proj0": [P(K+1), ("T","L.wrong",eq(NAT, proj("L.P",0,mk(3,4)), lit(3)), refl(NAT,lit(3)))],
"proj1as0": [P(K+1), ("T","L.wrong",eq(NAT, proj("L.P",1,mk(3,4)), lit(3)), refl(NAT,lit(3)))],
"eta": [P(K+1), ("T","L.wrong",pi(app(c("L.P"),NAT), eq(app(c("L.P"),NAT), v(0), app(c("L.P.mk"),NAT,proj("L.P",0,v(0)),proj("L.P",1,v(0))))), lam(app(c("L.P"),NAT), refl(app(c("L.P"),NAT),v(0))))],
"zero": [("I", K, ("L.Two", sort(1), [("L.Two.a", c("L.Two")), ("L.Two.b", c("L.Two"))])), ("T","L.wrong",eq(NAT, app(c("L.Two.rec", 1), lam(c("L.Two"), NAT), lit(3), lit(4), c("L.Two.b")), lit(4)), refl(NAT, lit(4)))],
"nested": [P(K+1), ("I", 0, ("L.N", sort(1), [("L.N.l", c("L.N")),("L.N.mk", pi(app(c("L.P"), c("L.N")), c("L.N")))])), IFF],
"nestedneg": [("I", K+1, ("L.F", pi(sort(1), sort(1)), [("L.F.mk", pi(sort(1), pi(pi(v(0),FALSE), app(c("L.F"), v(1)))))])), ("I", 0, ("L.N", sort(1), [("L.N.mk", pi(app(c("L.F"), c("L.N")), c("L.N")))])), IFF],
"index": [("I", K, ("L.Q", pi(NAT, sort(1)), [("L.Q.mk", app(c("L.Q"), lit(0)))])), IFF],
"notparam": [("I", K+1, ("L.Q", pi(NAT, sort(1)), [("L.Q.mk", pi(NAT, app(c("L.Q"), lit(0))))])), IFF],
"many": [("I", 2, ("L.Q", pi(NAT, sort(1)), [("L.Q.mk", pi(NAT, app(c("L.Q"), v(0))))])), IFF],
}
import tempfile
for k in which or C: j(k, C[k])
