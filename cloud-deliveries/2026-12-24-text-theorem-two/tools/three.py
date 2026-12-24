"""The three texts: made by the emitter, written as they are."""
from image import *

x = lambda name: ["local", name]
three = {
 # x + 2, the program of docs/start/first.json in its smallest form
 "sum": start({"r":["prim","add",["a","b"]],"a":x("d.x"),"b":["literal","two"]},"r",pool={"two":2},entry="d"),
 # (x + 2) - (3 - x): nested on both sides, two operations
 "nested": start({"root":["prim","sub",["left","right"]],"left":["prim","add",["a","b"]],"right":["prim","sub",["c","e"]],
    "a":x("main.n"),"b":["literal","two"],"c":["literal","three"],"e":x("main.n")},"root",pool={"two":2,"three":3},parameter="n"),
 # compare(((x + x) + 7) + x, 100 - (x + 1)): deep, a comparison on top
 "deep": start({"s0":["prim","compare",["s1","s6"]],"s1":["prim","add",["s2","s5"]],"s2":["prim","add",["s3","s4"]],"s3":["prim","add",["s31","s32"]],
    "s31":x("f.x"),"s32":x("f.x"),"s4":["literal","seven"],"s5":x("f.x"),"s6":["prim","sub",["s7","s8"]],"s7":["literal","hundred"],
    "s8":["prim","add",["s81","s82"]],"s81":x("f.x"),"s82":["literal","one"]},"s0",pool={"one":1,"seven":7,"hundred":100},entry="f"),
}
if __name__ == "__main__":
    OUT = Path(sys.argv[3])
    for name, s in three.items():
        (OUT / (name + ".c.txt")).write_bytes(text(s).encode()); (OUT / (name + ".json")).write_bytes(raw(s))
