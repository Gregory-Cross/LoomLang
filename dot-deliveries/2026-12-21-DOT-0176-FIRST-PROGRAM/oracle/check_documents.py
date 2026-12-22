"""Compare stored/returned compatibility bits with independent H4/H6 oracle.

Run alongside replay_document.py on the delivered JSON labels. Intentionally
does not import the generator or its evaluator. These are modeled row values
at the named call returns, not captures from an installed compiler.
"""
from collections import Counter
import json
from pathlib import Path
import sys

from check_matching import oracle, xor_truth_table
from replay_document import Machine, read_program

def edge_set(mates):
    t = len(mates)
    assert all(type(v) is int and 0 <= v < t and i != v and mates[v] == i
               for i,v in enumerate(mates)), "not a mate involution"
    return tuple((i,v) for i,v in enumerate(mates) if i < v)

def consist(cells):
    out = []
    while cells != ():
        a,cells = cells
        out.append(a)
    return out

class ValueChecks(Machine):
    def __init__(self,d,rank_cert,size):
        super().__init__(d)
        self.n = size
        self.expected = rank_cert["matrix"]
        self.index = {m:i for i,m in enumerate(rank_cert["matchings"])}
        self.bits = {}
        self.full_tables = 0
        self.table_guards = []
        self.eliminations = 0

    def ev(self, fn, site, env, depth, tail):
        capture = tail and site == self.defs[fn]["root"]
        result,origin = super().ev(fn,site,env,depth,tail)
        if not capture:
            return result,origin
        if fn == "walk" and env["walk.d"] == 0:
            assert env["walk.t"] == self.n and env["walk.v"] == 0
            i = self.index[edge_set(env["walk.a"])]
            j = self.index[edge_set(env["walk.b"])]
            assert (i,j) not in self.bits
            assert result == self.expected[i][j], ("wrong walk value",i,j,result)
            self.bits[i,j] = result
        if fn == "rows" and env["rows.i"] == 0:
            order = [self.index[edge_set(x)] for x in env["rows.pairs"]][::-1]
            rows = consist(result)
            assert len(rows) == len(order) == len(self.index)
            actual = [consist(row) for row in rows]
            assert actual == [[self.expected[i][j] for j in order] for i in order]
            self.full_tables += 1
        if fn == "check":
            good = xor_truth_table(env["check.xor"])
            assert result[0:3] == ("case","tablecheck",2)
            assert result[3] == (0 if good else 1)
            assert result[4] == (env["check.xor"] if good else 0)
            self.table_guards.append(result[3])
        if fn == "elim" and env["elim.h"] == 0:
            assert xor_truth_table(env["elim.xor"])
            self.eliminations += 1
        return result,origin

def check(filename, references):
    path = Path(filename)
    size = int(path.name[1])
    d,_,_ = read_program(path)
    runner = ValueChecks(d,references[size],size)
    summary = runner.run()
    bad = path.name == "H6-BAD-XOR.json"
    cut = "SHORT" in path.name
    if bad:
        assert runner.table_guards == [1]
        assert runner.full_tables == len(runner.bits) == runner.eliminations == 0
        assert summary["result"] == 99 and summary["allowance_stop"] is None
    else:
        assert runner.table_guards == ([] if path.parent.name == "comparison" else [0])
        assert runner.full_tables == runner.eliminations == 1 and len(runner.bits) == len(runner.index)**2
        if cut:
            assert summary["result"] is None and summary["allowance_stop"] is not None
        else:
            assert summary["result"] == references[size]["rank"] and summary["allowance_stop"] is None
    return {"document":path.name, "matrix_entries_checked":len(runner.bits),
            "returned_full_matrices_checked":runner.full_tables,
            "table_guard_branches":runner.table_guards,
            "eliminations_completed":runner.eliminations,
            "result":summary["result"], "cut":bool(summary["allowance_stop"])}

if __name__ == "__main__":
    ref=oracle()
    print(json.dumps([check(name,ref) for name in sys.argv[1:]], indent=2))
