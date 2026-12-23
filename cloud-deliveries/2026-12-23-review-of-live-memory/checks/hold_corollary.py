"""A run stopped at hold can need more than largest_alive.  hold_corollary.py IMAGE"""
import sys
from runner import *
def go(L,after):
    d=envelope(dict(pool={"n":2},admissions={"h":"n"},offered=["h"],grant=dict(W=99,C=99,L=L),program=dict(entry="main",definitions={"main":dict(parameters=["p"],root="r",sites={"r":["tuple",[]]})}),context=dict(schedule=dict(selection=["main","r",1],after=after,cause="x"))))
    l=run(sys.argv[1],d)[1][-1]; return l["largest_alive"],l["projection"]["stop"]
for a in ("before-quote","hold","commit"): print(a,[(L,)+go(L,a) for L in (99,4,3)])
