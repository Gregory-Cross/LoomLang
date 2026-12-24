from image import *
from three import three
s = three["sum"]; t = text(s); right = evaluator(s)["ordinary"]
for name, old in [("release of cell 1 left out", "if(!a1_release(r,&f,1,false)) return M1_INVALID;\n"), ("release of the result left out", "if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;\n"), ("abandon left out", "a1_abandon(r,&f);\n")]:
    code, out, why = image(s, [(old, "")], name)["ordinary"]
    print(name, code, out == right[1], why.strip())
