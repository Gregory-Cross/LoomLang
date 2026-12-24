"""wide.py: for each width w of a group's widest call, what the check of the image says to the assembly text of WINGCC. The entry calls f(n) and waits,
f hands over to g with w arguments, g hands over to f with one. Printed: w, and either "taken" or what is refused."""
import json, sys
import lab


def program(w):
    f = {"r": ["case_of", "t", "order", [[2, "c"]], "e"], "t": ["prim", "compare", ["ta", "tb"]], "ta": ["local", "f.n"], "tb": ["literal", "zero"], "e": ["local", "f.n"],
         "c": ["call", "g", ["k", *["a%d" % i for i in range(1, w)]]], "k": ["prim", "sub", ["ka", "kb"]], "ka": ["local", "f.n"], "kb": ["literal", "one"], **{"a%d" % i: ["local", "f.n"] for i in range(1, w)}}
    return lab.start(dict(m=dict(parameters=["p"], root="r", sites={"r": ["tuple", ["c"]], "c": ["call", "f", ["a"]], "a": ["local", "m.p"]}), f=dict(parameters=["n"], root="r", sites=f),
                          g=dict(parameters=["p%d" % i for i in range(w)], root="r", sites={"r": ["call", "f", ["a"]], "a": ["local", "g.p0"]})), "m", 3)


if __name__ == "__main__":
    for w in map(int, sys.argv[1:] or "1 2 3 4 5 6 7 8 9 10 11 12 13 16 24 32 64 100".split()):
        print(json.dumps({w: lab.checked(lab.data_of(program(w))) or "taken"}))
