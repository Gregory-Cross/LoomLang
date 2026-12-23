"""p3b.py P_DIR/p3_cells_reversed -> p7_cells_shifted : one unused cell below the temporaries, in the resolver AND in the check (arms.places)."""
import sys,shutil,pathlib
base,out=map(pathlib.Path,sys.argv[1:3]);shutil.rmtree(out,ignore_errors=True);shutil.copytree(base/"compiler",out/"compiler")
def ed(n,a,b):
    f=out/"compiler/m2/machine"/n;t=f.read_bytes().decode();assert t.count(a)==1;f.write_bytes(t.replace(a,b).encode())
ed("calls.py","            slot = len(formals) + variables + slots[holders[occ]]\n","            slot = len(formals) + variables + slots[holders[occ]] + 1\n")
ed("calls.py","variables + temporaries - len(ids)))" if False else "                                      variables + temporaries - len(ids)))","                                      variables + temporaries - len(ids) + 1))")
if len(sys.argv)>3:
    ed("arms.py","    starts[definition.root] = formals, formals + sizes[definition.root][0]\n","    starts[definition.root] = formals, formals + sizes[definition.root][0] + 1\n")
    ed("arms.py","    return cells, variables, formals + sum(sizes[definition.root])\n","    return cells, variables, formals + sum(sizes[definition.root]) + 1\n")
