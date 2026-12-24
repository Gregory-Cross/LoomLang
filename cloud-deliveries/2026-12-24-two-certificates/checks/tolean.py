"""Write Program.lean of a program of edition 4: the terms, and for each definition the equation that its body writes down."""
import sys, json, textwrap
sys.path.insert(0, sys.argv[1] + "/base/docs/start/prove"); sys.path.insert(0, sys.argv[1] + "/my")
import generate
from progs import refute, sos
OPS = {"and": "band", "or": "bor", "xor": "bxor"}
class G(generate.Generate):
    def expr(self, n, t, env):
        x = self.defs[n]["sites"][t]
        if x[0] == "prim":
            self.seen.add(t); a, b = x[2]; return f'(.prim ⟨"{n}", "{t}"⟩ .{OPS.get(x[1], x[1])} {self.expr(n, a, env)} {self.expr(n, b, env)})'
        return super().expr(n, t, env)
def wrap(s): return "\n".join("\n".join(textwrap.wrap(l, 140, subsequent_indent="  ", break_long_words=False, break_on_hyphens=False)) for l in s.split("\n"))
def make(prog, ns, head):
    g = G(json.loads(json.dumps(prog))); out = [f"import Shelf4.Meaning\n/-\n{head}\n-/\nset_option maxRecDepth 100000\nset_option maxHeartbeats 20000000\nnamespace LoomE4.{ns}"]; th = []
    for i, (n, d) in enumerate(g.defs.items()):
        g.seen = set(); ps = d["parameters"]
        if "root" in d:
            out.append(f"def body_{n} : Expr := {g.expr(n, d['root'], [n + '.' + p for p in ps])}\ndef def_{n} : Def := ⟨\"{n}\", {len(ps)}, .plain body_{n}⟩")
            th.append(f"theorem val_{n} (vs : List Value) : program.value {i} vs = ev program.value vs body_{n} := value_plain (d := def_{n}) rfl rfl")
        else:
            rs = []
            for j, r in enumerate(d["rules"]):
                pats, vs = [], []
                for p in r["patterns"]: a, b = g.pat(p); pats.append(a); vs += b
                rs.append(f"⟨[{', '.join(pats)}], {g.expr(n, r['body'], [f'{n}.r{j}.{v}' for v in vs])}⟩")
            out.append(f"def rules_{n} : List Rule := [{', '.join(rs)}]\ndef def_{n} : Def := ⟨\"{n}\", {len(ps)}, .ruled rules_{n}⟩")
            th.append(f"theorem val_{n} (vs : List Value) : program.value {i} vs = (firstMatch rules_{n} vs).bind fun r => ev program.value r.1 r.2 := value_ruled (d := def_{n}) rfl rfl")
        assert g.seen == set(d["sites"])
    out.append(f"def program : Program := ⟨[], [{', '.join('def_' + n for n in g.defs)}], {len(g.defs) - 1}⟩")
    return wrap("\n".join(out + th)) + f"\nend LoomE4.{ns}\n"
A = """The program of `examples/23-refutation`, as the audit compares it with that file. Definitions are numbered by place, and a variable by its
distance to the innermost binder. T holds the clauses ⟨p, q⟩ and after them the steps ⟨p, q, number, number, …⟩.

 0 clauses  the first i entries of T are pairs of numbers
 1 follows  step k follows from earlier clauses, from place j of its row c on; p are the variables taken to be false so far, q those to be true
 2 steps    every step from k to the first without a literal follows
 3 next     after a step: 1 if it had no literal, or the next step; ⟨k⟩ if it didn't follow
 4 begin    after the look at the clauses: the steps, or 0
 5 main     the entry: a pair ⟨m, T⟩"""
B = """The program of `examples/24-never-negative`, as the audit compares it with that file. Definitions are numbered by place, and a variable by
its distance to the innermost binder. A term is ⟨a, b, exponents⟩, for a − b times the monomial. Variable i gets the value 2^(s·tⁱ).

 0 place    n·tʲ and the first j exponents as digits in base t; ⟨⟩ if one of them isn't below b
 1 poly     A, B and C, and to each what the first i terms of p give: the parts a, the parts b, and all coefficients
 2 squares  the same for the first i weights and squares, and at the end the comparison
 3 main     the entry: ⟨h, s, P, W⟩"""
R = sys.argv[1] + "/base/reference/lean/E4-shelf/Shelf4/"
open(R + "Refute/Program.lean", "w").write(make(refute, "Refute", A)); open(R + "Squares/Program.lean", "w").write(make(sos, "Squares", B))
