"""Values as written in the author's rows."""
from loom import Case
def val_(j): return j if type(j) is int else tuple(map(val_,j[1:])) if j[0]=="tuple" else Case(j[1],j[2],val_(j[3]))
