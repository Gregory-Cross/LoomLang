"""Rival A, primes below N, edition 3: a sieve of the odd numbers on a chain of cells (matching is free).
Cell i stands for 2i+1: c.0 struck, c.1 candidate, c.2 end, c.3 end after a pass that struck nothing (p*p beyond N).
A pass for the prime p = 2i+1 copies the chain, steps with a unary counter of p cells, skips the first i-1 multiples and strikes from p*p on.
Writes a.json (no table) and a-table.json (a literal table of answers for N < 4096 in front of the same program)."""
import json, os, sys
from loomkit import Case, program
from rivals import CONV
END = Case("c", 2, ())
C = {"c": 4, "u": 2, "bits": 3}
call = lambda *a: ("call", *a); lit = lambda v: ("lit", v); mk = lambda c, i, x: ("mk", c, i, x)
U = lambda x: ("u", 1, x); U0 = ("u", 0); c = lambda f, x: ("c", f, x)
SM = 10
def pi(n):
    s = bytearray([1]) * max(n, 2); s[0] = s[1] = 0
    for q in range(2, int(n ** .5) + 1):
        if s[q]: s[q*q:n:q] = bytes(len(range(q*q, n, q)))
    return sum(s[:n])
D = {**CONV,
 # bits lowest first, without the lowest digit -> highest first -> chain of N//2 candidates
 "drop": [([("bits", 1, "x")], call("rev", "x", lit(Case("bits", 0, ())))), ([("bits", 2, "x")], call("rev", "x", lit(Case("bits", 0, ()))))],
 "rev": [([("bits", 0), "a"], "a"), ([("bits", 1, "x"), "a"], call("rev", "x", mk("bits", 1, "a"))), ([("bits", 2, "x"), "a"], call("rev", "x", mk("bits", 2, "a")))],
 "bld": [([("bits", 0), "a"], "a"), ([("bits", 1, "x"), "a"], call("bld", "x", call("d2", "a", lit(Case("c", 2, ()))))),
         ([("bits", 2, "x"), "a"], call("bld", "x", mk("c", 1, call("d2", "a", lit(Case("c", 2, ()))))))],
 "d2": [([c(1, "x"), "a"], call("d2", "x", mk("c", 1, mk("c", 1, "a")))), (["e", "a"], "a")],
 "first": [([c(1, "x")], call("loop", mk("c", 0, "x"), lit(Case("u", 1, Case("u", 0, ())))))],
 # loop(S, I): I = i (unary), p = 2i+1 the next prime. Passes copy onto an accumulator (reversed), rv turns it back
 "loop": (["S", "I"], call("pa", "S", "I", call("dbl", "I", lit(Case("u", 1, Case("u", 0, ())))), "I", lit(END), "I")),
 "dbl": [([U("x"), "a"], call("dbl", "x", mk("u", 1, mk("u", 1, "a")))), ([U0, "a"], "a")],
 "pa": [([c(0, "x"), U("I"), "P", "J", "a", "Z"], call("pa", "x", "I", "P", "J", mk("c", 0, "a"), "Z")), ([c(1, "x"), U("I"), "P", "J", "a", "Z"], call("pa", "x", "I", "P", "J", mk("c", 1, "a"), "Z")),
        ([c(1, "x"), U0, "P", U("J"), "a", "Z"], call("pb", "x", "P", "P", "J", mk("c", 1, "a"), "Z"))],
 # pb: skipping, K cells to the next multiple; reaching the end here means p*p >= N: count
 "pb": [([c(2, "x"), "K", "P", "J", "a", "Z"], call("cnt", "a", 1)),
        ([c(0, "x"), U(U0), "P", U("J"), "a", "Z"], call("pb", "x", "P", "P", "J", mk("c", 0, "a"), "Z")), ([c(1, "x"), U(U0), "P", U("J"), "a", "Z"], call("pb", "x", "P", "P", "J", mk("c", 1, "a"), "Z")),
        ([c(0, "x"), U(U0), "P", U0, "a", "Z"], call("pc", "x", "P", "P", mk("c", 0, "a"), "Z")), ([c(1, "x"), U(U0), "P", U0, "a", "Z"], call("pc", "x", "P", "P", mk("c", 0, "a"), "Z")),
        ([c(0, "x"), U("K"), "P", "J", "a", "Z"], call("pb", "x", "K", "P", "J", mk("c", 0, "a"), "Z")), ([c(1, "x"), U("K"), "P", "J", "a", "Z"], call("pb", "x", "K", "P", "J", mk("c", 1, "a"), "Z"))],
 "pc": [([c(2, "x"), "K", "P", "a", "Z"], call("rv", "a", lit(END), "Z")),
        ([c(0, "x"), U(U0), "P", "a", "Z"], call("pc", "x", "P", "P", mk("c", 0, "a"), "Z")), ([c(1, "x"), U(U0), "P", "a", "Z"], call("pc", "x", "P", "P", mk("c", 0, "a"), "Z")),
        ([c(0, "x"), U("K"), "P", "a", "Z"], call("pc", "x", "K", "P", mk("c", 0, "a"), "Z")), ([c(1, "x"), U("K"), "P", "a", "Z"], call("pc", "x", "K", "P", mk("c", 1, "a"), "Z"))],
 "rv": [([c(0, "x"), "b", "Z"], call("rv", "x", mk("c", 0, "b"), "Z")), ([c(1, "x"), "b", "Z"], call("rv", "x", mk("c", 1, "b"), "Z")), (["x", "b", "Z"], call("nx", "b", "Z", lit(Case("u", 0, ()))))],
 # nx(S, I, A): pass cells 0..i, then find the next candidate; then look at the end
 "nx": (["S", "I", "A"], call("n1", "S", "I", "A", "S")),
 "n1": [([c(0, "x"), U("I"), "A", "S"], call("n1", "x", "I", mk("u", 1, "A"), "S")), ([c(1, "x"), U("I"), "A", "S"], call("n1", "x", "I", mk("u", 1, "A"), "S")),
        ([c(1, "x"), U0, "A", "S"], call("n2", "x", mk("u", 1, "A"), "S"))],
 "n2": [([c(0, "x"), "A", "S"], call("n2", "x", mk("u", 1, "A"), "S")), ([c(1, "x"), "A", "S"], call("loop", "S", "A")), (["x", "A", "S"], call("cnt", "S", 1))],
 "cnt": [([c(0, "x"), "n"], call("cnt", "x", "n")), ([c(1, "x"), "n"], call("cnt", "x", ("add", "n", 1))), (["x", "n"], "n")],
}
def build(table):
    T = lit(tuple(Case("option", 1, pi(n)) for n in range(table)))
    d = dict(D); d["main"] = (["N"], ("of", ("get", T, "N"), "option", {1: "@"}, call("first", call("bld", call("drop", call("tobits", "N")), lit(Case("c", 2, ()))))))
    return program(d, C)
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for name, t in (("a.json", SM), ("a-table.json", 4096)):
        open(os.path.join(here, name), "w").write(json.dumps(build(t), separators=(",", ":")))
