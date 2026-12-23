#!/usr/bin/env python3
"""Independent implementation of PAGE.md's JSONL trial.

Ownership uses refcounts including outgoing references; every extant formed
block has at least one incoming reference and formation edges point backwards.
The trampoline keeps the host's generator stack separate from the measured F.
"""
from collections import Counter
import sys
import json


def bits(n):
    return max(1, n.bit_length())


def children(e):
    t = e[0]
    if t in ('literal', 'local'):
        return []
    if t == 'tuple':
        return e[1]
    if t == 'case':
        return [e[3]]
    if t == 'length':
        return [e[1]]
    if t == 'get':
        return e[1:3]
    if t in ('prim', 'call'):
        return e[2]
    raise ValueError(t)


def pattern_vars(p):
    if p is None:
        return 0
    if p[0] == 'var':
        return 1
    return pattern_vars(p[3])


def frame_size(d):
    memo = {}
    def reserve(site):
        if site in memo:
            return memo[site]
        e = d['sites'][site]
        if e[0] == 'let':
            r = max(reserve(e[2]), 1 + reserve(e[3]))
        elif e[0] == 'analysis':
            r = max([1, reserve(e[1])] + [1 + reserve(arm[2]) for arm in e[3]] + ([reserve(e[4])] if e[4] is not None else []))
        else:
            r = max([1] + [i + reserve(s) for i, s in enumerate(children(e))])
        memo[site] = r
        return r
    if 'root' in d:
        r = reserve(d['root'])
    else:
        r = max(sum(pattern_vars(p) for p in rule['patterns']) + reserve(rule['body']) for rule in d['rules'])
    return 1 + len(d['params']) + r


class Stop(Exception):
    pass


class Tail:
    def __init__(self, args):
        self.args = args


def trampoline(root):
    stack = [root]
    v = None
    while stack:
        try:
            next_gen = stack[-1].send(v)
        except StopIteration as done:
            stack.pop()
            v = done.value
        else:
            stack.append(next_gen)
            v = None
    return v


class Model:
    def __init__(self, inp):
        self.inp = inp
        self.W, self.C, self.L = inp['W'], inp['C'], inp['L']
        self.defs = inp['defs']
        self.F = {k: frame_size(v) for k, v in self.defs.items()}
        self.V = self.R = self.serial = self.peak = 0
        self.events = []
        self.visits = Counter()
        self.refs = {}
        self.sizes = {}
        # A value is int, ('tuple', tuple(ids)), or ('case', family, choice, id).
        self.values = {'empty': ('tuple', ()), 'none': ('case', 'option', 0, 'empty')}
        for name, val in inp['pool'].items():
            if isinstance(val, int):
                raw = val
            elif val[0] == 'tuple':
                raw = ('tuple', tuple('doc:' + n for n in val[1]))
            else:
                raw = ('case', val[1], val[2], 'doc:' + val[3])
            self.values['doc:' + name] = raw

    def hold(self, ident):
        if ident in self.refs:
            self.refs[ident] += 1
        return ident

    def outgoing(self, raw):
        if isinstance(raw, int):
            return ()
        if raw[0] == 'tuple':
            return raw[1]
        return (raw[3],)

    def drop(self, ident):
        # Cascading drops are iterative; a block's outgoing edge is released once.
        todo = [ident]
        while todo:
            ident = todo.pop()
            if ident not in self.refs:
                continue
            self.refs[ident] -= 1
            if self.refs[ident] == 0:
                del self.refs[ident]
                self.V -= self.sizes.pop(ident)
                todo.extend(self.outgoing(self.values.pop(ident)))

    def form(self, raw, size):
        self.serial += 1
        ident = 'formed:' + str(self.serial)
        self.values[ident] = raw
        self.sizes[ident] = size
        self.refs[ident] = 1
        self.V += size
        for obj in self.outgoing(raw):
            self.hold(obj)
        return ident

    def decode(self, ident):
        raw = self.values[ident]
        if isinstance(raw, int):
            return raw
        if raw[0] == 'tuple':
            return [self.decode(x) for x in raw[1]]
        return ['case', raw[1], raw[2], self.decode(raw[3])]

    def h(self, ident):
        raw = self.values[ident]
        return bits(raw) if isinstance(raw, int) else 1

    def purchase(self, d, site, row, operands, w, c, g=0, raw=None, alias=None, frame=0):
        k = (d, site)
        self.visits[k] += 1
        e = {'site': [d, site, self.visits[k]], 'row': row, 'operands': list(operands), 'quote': [w,c], 'V': self.V, 'R': self.R, 'g':g, 'outcome':'paid', 'result': None, 'deficit':None}
        if self.W < w:
            e['outcome'] = 'work'
        elif self.C < c:
            e['outcome'] = 'construction'
        elif g > 0 and self.L is not None and self.V + self.R + g > self.L:
            e['outcome'] = 'live'
            e['deficit'] = self.V + self.R + g - self.L
        self.events.append(e)
        if e['outcome'] != 'paid':
            raise Stop(e['outcome'])
        self.W -= w
        self.C -= c
        self.peak = max(self.peak, self.V + self.R + g)
        self.R += frame
        if raw is not None:
            e['result'] = self.form(raw, c)
        elif alias is not None:
            e['result'] = self.hold(alias)
        return e['result']

    def match(self, p, ident, bindings):
        if p is None:
            return self.values[ident] == ('tuple', ())
        if p[0] == 'var':
            bindings[p[1]] = ident
            return True
        raw = self.values[ident]
        if isinstance(raw, int) or raw[0] != 'case' or tuple(raw[1:3]) != tuple(p[1:3]):
            return False
        return self.match(p[3], raw[3], bindings)

    def activation(self, d, args):
        definition = self.defs[d]
        while True:
            # Parameter owners survive even when their names are inaccessible.
            if 'root' in definition:
                names = dict(zip(definition['params'], args))
                keep = []
                root = definition['root']
            else:
                for rule in definition['rules']:
                    names = {}
                    if all(self.match(p, ident, names) for p, ident in zip(rule['patterns'], args)):
                        break
                else:
                    raise Stop('no-rule')
                keep = list(names.values())
                for ident in keep:
                    self.hold(ident)
                root = rule['body']
            result = yield self.evaluate(d, root, names, True)
            for ident in args:
                self.drop(ident)
            for ident in keep:
                self.drop(ident)
            if isinstance(result, Tail):
                # All let/analysis binders have unwound by this point. F stays open.
                args = result.args
            else:
                self.R -= self.F[d]
                return result

    def evaluate(self, d, site, names, whole):
        e = self.defs[d]['sites'][site]
        t = e[0]
        if t == 'literal' or t == 'local':
            alias = 'doc:' + e[1] if t == 'literal' else names[e[1]]
            return self.purchase(d, site, t, [], 1, 0, alias=alias)
        if t == 'let':
            ident = yield self.evaluate(d, e[2], names, False)
            names[e[1]] = ident
            result = yield self.evaluate(d, e[3], names, whole)
            del names[e[1]]
            self.drop(ident)
            return result
        if t == 'analysis':
            ident = yield self.evaluate(d, e[1], names, False)
            value = self.values[ident]
            selected = None
            correct = not isinstance(value, int) and value[0] == 'case' and value[1] == e[2]
            if correct:
                selected = next((arm for arm in e[3] if arm[0] == value[2]), None)
            if selected is not None:
                _, name, arm = selected
                payload = self.hold(value[3])
                self.drop(ident)
                names[name] = payload
                result = yield self.evaluate(d, arm, names, whole)
                del names[name]
                self.drop(payload)
                return result
            self.drop(ident)
            if correct and e[4] is not None:
                result = yield self.evaluate(d, e[4], names, whole)
                return result
            return self.hold('none')
        args = []
        for child in children(e):
            arg = yield self.evaluate(d, child, names, False)
            args.append(arg)
        if t == 'call':
            callee = e[1]
            if whole and d == callee:
                self.purchase(d, site, 'jump', args, 1, 0)
                return Tail(args)
            f = self.F[callee]
            self.purchase(d, site, 'call', args, 1, 0, g=f, frame=f)
            result = yield self.activation(callee, args)
            return result
        raw = alias = None
        row = t
        if t == 'tuple':
            c = 1 + len(args)
            w = c + sum(self.h(a) for a in args)
            raw = ('tuple', tuple(args))
        elif t == 'case':
            c = 2
            w = 2 + self.h(args[0])
            raw = ('case', e[1], e[2], args[0])
        elif t == 'length':
            raw = len(self.values[args[0]][1])
            c = bits(raw)
            w = 1 + c
        elif t == 'get':
            index = self.values[args[1]]
            w, c = 2 + bits(index), 0
            seq = self.values[args[0]][1]
            alias = seq[index] if index < len(seq) else 'none'
        elif t == 'prim':
            row = e[1]
            x,y = (self.values[a] for a in args)
            a,b = bits(x),bits(y)
            m,p = max(a,b),bits(2*(a+b+2))
            if row == 'add':
                w = a+b+3*(m+1)+4*p
                raw = x+y
                c = bits(raw)
            elif row == 'sub':
                w = a+b+a+4*p+2*(m+1)
                raw = max(0,x-y)
                c = bits(raw)
            elif row == 'compare':
                w = a+b+4+4*p+(2*m if a == b else 0)
                c = 2
                raw = ('case', 'order', 0 if x < y else 1 if x == y else 2, 'empty')
            else:
                raise ValueError(row)
        else:
            raise ValueError(t)
        result = self.purchase(d, site, row, args, w, c, g=c, raw=raw, alias=alias)
        for ident in args:
            self.drop(ident)
        return result

    def run(self):
        inp = self.inp
        entry = inp['entry']
        arg = 'doc:' + inp['arg']
        f = self.F[entry]
        value = None
        try:
            self.purchase(entry, '$entry', 'entry', [arg], 1, 0, g=f, frame=f)
            result = trampoline(self.activation(entry, [self.hold(arg)]))
            value = self.decode(result)
            self.drop(result)
            outcome = 'return'
        except Stop as exc:
            outcome = str(exc)
            # No post-stop events; explicitly discard all remaining ownership/frames.
            self.refs.clear()
            self.sizes.clear()
            self.R = self.V = 0
        return {'id':inp['id'], 'outcome':outcome, 'value':value, 'peak':self.peak, 'paid':[inp['W']-self.W, inp['C']-self.C], 'events':self.events}


if __name__ == '__main__':
    # The admitted trial uses unbounded exact natural integers.
    if hasattr(sys, 'set_int_max_str_digits'):
        sys.set_int_max_str_digits(0)
    for line in sys.stdin:
        print(json.dumps(Model(json.loads(line)).run(), ensure_ascii=False, separators=(',', ':')))
