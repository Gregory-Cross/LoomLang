"""Plants a price fault in the reviewer's rows: every comparison of model_check.py must then report bad rows. usage: plants_model.py AUTHOR_DIR"""
import sys, io, contextlib, mini
for name in ("ex_and", "ex_xor", "ex_shr", "ex_width", "ex_low", "compare", "sub"):
    old = getattr(mini, name) if hasattr(mini, name) else None
    f = (lambda g: lambda *a: ((lambda r: (r[0] + 1,) + tuple(r[1:]) if isinstance(r[0], int) else ((r[0][0] + 1, r[0][1]), r[1]))(g(*a))))(old)
    setattr(mini, name, f)
    if name == "ex_width": f2 = f
    src = open(sys.path[0] + "/model_check.py").read().split("# claims from sums")[0]
    g = {"__name__": "x"}; b = io.StringIO()
    import shapes; setattr(shapes, name, f)
    with contextlib.redirect_stdout(b): exec(compile(src, "m", "exec"), g)
    print("plant", name, "+1:", [x.split(":")[0].split(".")[0] + " " + x.split("bad ")[1].split(" ")[0] for x in b.getvalue().splitlines() if x[:3] in ("LOW", "WAL", "DEN", "CAS")])
    setattr(mini, name, old); setattr(shapes, name, old)
