"""Draws texts straight from the grammar, in the ways a person may write: all six comparisons, `is`, guards and else, several
lines or ;, cases, rules, names with quotes, constants. Nothing of the tool is imported. About one in ten has a wrong place."""
import random
class T:
    def __init__(s, seed): s.r = random.Random(seed); s.n = 0
    def new(s, stem='v'): s.n += 1; return f'{stem}{s.n}'
    def const(s): return s.r.choice(['0', '1', '7', '12', 'five', 'truth.1', 'option.0', 'colour.2', 'pair'])
    def atom(s, e, d):
        r = s.r; k = r.random()
        if d <= 0 or k < .35: return r.choice(e) if e and r.random() < .7 else s.const()
        if k < .45: return f"{r.choice(e)}[{r.choice(['0', '1', '2'])}]" if e else '<0, 1>[1]'
        if k < .55: return '<' + ', '.join(s.expr(e, d - 1) for _ in range(r.randrange(4))) + '>'
        if k < .63: return f"option.1({s.expr(e, d - 1)})"
        if k < .75: return f"f({s.expr(e, d - 1)}, {s.expr(e, d - 1)})"
        if k < .8: return f"g({s.expr(e, d - 1)})"
        if k < .88: return f"{r.choice(['divmod', 'shr', 'and', 'or', 'xor', 'compare'])}({s.sum(e, d - 1)}, {s.sum(e, d - 1)})"
        if k < .92: return f"length({s.sum(e, d - 1)})"
        return f"({s.expr(e, d - 1)})" if r.random() < .3 else f"({s.sum(e, d - 1)})"
    def sum(s, e, d):
        r = s.r; k = r.random()
        if k < .6: return s.atom(e, d)
        sign = r.choice([' + ', ' - ', '*', '*']); name = f"{s.new('s')}:" if r.random() < .1 else ''
        return sign.join([s.atom(e, d - 1), name + s.atom(e, d - 1), *([s.atom(e, d - 1)] if r.random() < .3 else [])]) if r.random() < .97 else f'{s.atom(e, 0)} + {s.atom(e, 0)} - 1'
    def expr(s, e, d):                       # in one line; let, if and case with ; inside brackets
        r = s.r
        if d <= 0 or r.random() < .75: return s.sum(e, d)
        k = r.random()
        if k < .4: q, e2 = s.ask(e, d - 1); return f"(if {q} then {s.sum(e2, d - 1)} else {s.sum(e, d - 1)})"
        if k < .6: q, e2 = s.ask(e, d - 1); return f"(if {q} then {s.sum(e2, d - 1)}; {s.sum(e, d - 1)})"
        if k < .8: v = s.new(); return f"(let {v} = {s.sum(e, d - 1)}; {s.sum([*e, v], d - 1)})"
        if k < .85: v = s.new(); return f"(let {v} = if {s.ask(e, 0)[0]} then 1; 2; {v})"      # refused: whose is the ;
        c = s.new('c'); return f"(case {s.sum(e, d - 1)}; option.1({c}) -> {s.sum([*e, c], d - 1)}; else -> {s.sum(e, d - 1)})"
    def ask(s, e, d):
        r = s.r
        if r.random() < .7: return f"{s.sum(e, d)} {r.choice(['=', '!=', '<', '<=', '>', '>='])} {s.sum(e, d)}", e
        k = r.random(); c = s.new('c')
        if k < .3: return f"{s.sum(e, d)} is option.1({c})", [*e, c]
        return f"{s.sum(e, d)} is {'not ' if k < .6 else ''}{r.choice(['truth.0', 'truth.1', 'option.1', 'order.2', 'colour.0'])}", e
    def block(s, e, d, ind):                 # lines
        r = s.r; out = []; pad = ' ' * ind
        for _ in range(r.randrange(3 if d > 0 else 1)):
            if r.random() < .5:
                v = s.new(); q = f"'{v}'" if r.random() < .1 else v
                if r.random() < .25 and d > 0: out += [f'{pad}let {q} =', *s.block(e, d - 1, ind + r.choice([2, 4, 2, 2, 2, 0]))]
                else: out.append(f'{pad}let {q} = {s.expr(e, d - 1)}')
                e = [*e, v]
            else:
                q, e2 = s.ask(e, d - 1); name = f"{s.new('g')}:" if r.random() < .15 else ''
                if r.random() < .3: out += [f'{pad}{name}if {q} then', *s.block(e2, d - 1, ind + 2)]
                else: out.append(f'{pad}{name}if {q} then {s.expr(e2, d - 1)}')
        k = r.random()
        if d > 0 and k < .25:
            q, e2 = s.ask(e, d - 1); out += [f'{pad}if {q} then', *s.block(e2, d - 1, ind + 2)]
            if r.random() < .4: q, _ = s.ask(e, 0); out += [f'{pad}else if {q} then {s.expr(e, 0)}']
            out += [f'{pad}else', *s.block(e, d - 1, ind + 3)] if r.random() < .5 else [f"{' ' * (ind + (r.random() < .04))}else {s.expr(e, d - 1)}"]
        elif d > 0 and k < .4:
            out.append(f'{pad}case {s.sum(e, d - 1)}'); ks = r.sample(range(3), r.randint(1, 3))
            for j in ks:
                c = s.new('c'); b = r.random() < .3; out.append(f"{pad}  colour.{j}{f'({c})' if b else ''} -> {s.expr([*e, c] if b else e, d - 1)}")
            if len(ks) < 3 and r.random() < .95: out.append(f'{pad}  else -> {s.expr(e, d - 1)}')
        elif k < .5: out.append(f'{pad}{s.sum(e, d - 1)}\n{pad}   + {s.atom(e, 0)}')
        else: out.append(pad + s.expr(e, d))
        return out
    def text(s):
        r = s.r; out = ['edition 4', '# drawn', 'choice colour 3', 'five = 5', 'mask = 0b110', 'pair = <five, <1, mask>>', '']
        defs = [['main(x) =', *s.block(['x'], 3, 2)], ['f(a, b) =', *s.block(['a', 'b'], 2, 2)]]
        v = s.new('p'); defs.append([f'g(option.1({v})) =', *s.block([v], 2, 2), f'g({v}) = {s.expr([v], 1)}'])
        r.shuffle(defs)
        for d in defs: out += [*d, '']
        return '\n'.join([*out, f"input {r.choice(['3', '<3, 4>', 'option.1(five)', '<<1, 2>, 9, 5>'])}", 'grant 900 300', ''])
def draw(seed): return T(seed).text()
