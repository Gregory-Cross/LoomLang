"""The programs of CHOICES.md under both readings."""
from examples import *
R = load(SOURCE)
one = load(SOURCE.replace("jump = last and target == frame.name",
                          "jump = last and target == frame.name and len(self.frames) > 1"))
p = main(of("x", [(1, "v", call("main", "v"))], "x"), x=O(7))
print("N1 taken", seq(R(p)), "| other", seq(one(p)))
z = load(SOURCE.replace("parts=(ZERO, vx), cells=3", "parts=(ZERO, natural(vx.n)), cells=3"))
p = main(let("d", prim("divmod", prim("add", "x", 1), 0), T()))
print("N2 taken", seq(R(p)), "| other", seq(z(p)))
root = main(call("g", "x"), g=(["y"], call("h", "y")), h=(["z"], "z"))
rule = main(call("g", "x"), g=[(["y"], call("h", "y"))], h=(["z"], "z"))
print("N3 root", seq(R(root)), "| rule", seq(R(rule)))
r = R(main(prim("shl", 0, "x")))
print("B1", seq(r), r["paid"])
