"""Reconstructed normalized flow summaries of PRICE.md. Rank meanings in REPORT."""
from certificate import *
D={}
D["rev"]=guard(1,call("rev","tail"))
D["insR"]=guard(1,choice(leaf(),form(call("insR","tail"))))
D["insT"]=guard(1,choice(call("rev","any"),call("insT","tail")),call("rev","any"))
D["split"]=guard(2,call("split","dec2"),call("rev","any"))
D["mergeR"]=guard(2,choice(leaf(),form(call("mergeR","dec"))))
D["mergeT"]=guard(2,choice(call("rev","any"),call("mergeT","dec")),call("rev","any"))
D["sortR"]=guard(1,let(call("sortR","tail"),call("insR","tail")))
D["sortT"]=guard(1,let(call("insT","any"),call("sortT","tail")))
D["sortMR"]=guard(2,let(call("split","same"),let(call("sortMR","half"),let(call("sortMR","half"),call("mergeR","same")))))
D["sortMT"]=guard(2,let(call("split","same"),let(call("sortMT","half"),let(call("sortMT","half"),call("mergeT","same")))))
for f,g in [("IR","sortR"),("IT","sortT"),("MR","sortMR"),("MT","sortMT")]:D[f]=call(g)
P=prog("IR",D)
# The graph includes unused definitions, so the proof covers all of them.
# For exact wrapper nonempty/empty distinctions, guards would permit a sharper
# piecewise potential. Only affine/log templates here.
