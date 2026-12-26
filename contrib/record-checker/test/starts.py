"""The start documents that the tests use: those of edition 3 in this repository, and random ones."""
import glob
import json
import os
import random

REPOSITORY = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
EDITION = os.path.join(REPOSITORY, 'compiler', 'm2', 'editions', 'E3')
SUITE = os.path.join(REPOSITORY, 'reference', 'ocaml', 'a3b-program-starts.json')


def text(document):
    return json.dumps(document, ensure_ascii=False, separators=(',', ':')).encode()


def of_the_edition():
    """(name, bytes) of every edition 3 start in the repository. Files are taken byte for byte."""
    for path in sorted(glob.glob(os.path.join(EDITION, '*', '*.json'))):
        with open(path, 'rb') as f:
            yield os.path.relpath(path, EDITION).replace(os.sep, '/'), f.read()
    with open(os.path.join(EDITION, 'byte-cases.json'), encoding='utf-8') as f:
        cases = json.load(f)
    for group in ('reports', 'interruptions'):
        for case in cases[group]:
            yield 'byte-cases/' + case['offer']['start'], text(case['offer'])
    with open(SUITE, encoding='utf-8') as f:
        for start in json.load(f):
            yield 'a3b-suite/' + start['start'], text(start)


BUILT_IN = {'truth': 2, 'option': 2, 'order': 3}
DECLARED = {'ch': 3, 'one': 1, 'never': 0}
STRUCTURAL = ('let', 'case_of')


class Program:
    """One random start document. Only random() is drawn, so that a seed means the same everywhere."""

    def __init__(self, seed):
        self.random = random.Random(seed).random
        self.faulty = self.chance(.15)      # may break a rule of admission
        self.screened = self.chance(.05)    # may put an analysis below an operand
        self.ruled = self.chance(.7)        # a3b-pair: analyses and rules
        self.counts = {**BUILT_IN, **DECLARED}
        self.usable = [name for name, count in self.counts.items() if count]
        self.pool, self.labels = {}, {}

    def below(self, n):
        return int(self.random() * n)

    def pick(self, items):
        return items[self.below(len(items))]

    def chance(self, p):
        return self.random() < p

    def fault(self, p):
        return self.faulty and self.chance(p)

    # Values of the pool

    def label(self, entry):
        key = json.dumps(entry)
        if key not in self.labels:
            self.labels[key] = 'v%d' % len(self.labels)
            self.pool[self.labels[key]] = entry
        return self.labels[key]

    def natural(self):
        """Written as a number, or sometimes by its digits, the lowest first."""
        number = sum(self.below(2) << i for i in range(self.pick((0, 1, 1, 2, 3, 4, 7, 20, 70, 300))))
        label = self.label(number)
        if self.chance(.1):
            digits = format(number, 'b')[::-1]
            self.pool[label] = ['natural', len(digits), digits]
        return label

    def choice(self):
        name = self.pick(self.usable)
        return ('nope' if self.fault(.02) else name), self.counts[name] + self.below(2) if self.fault(.03) else self.below(self.counts[name]), self.counts[name]

    def value(self, depth):
        kind = self.below(5) if depth > 0 else 0
        if kind <= 1:
            return self.natural()
        if kind == 2:
            return self.label(['tuple', [self.value(depth - 1) for _ in range(self.below(3))]])
        name, number, count = self.choice()
        payload = self.label(['tuple', []]) if self.chance(.4) else self.value(depth - 1)
        return self.label(['case', name, count + self.fault(.02), number, payload])

    # Definitions

    def definition(self, name, parameters, later):
        sites = {}

        def site(expression):
            sites[identifier] = expression
            return identifier

        def leaf(scope):
            return ['local', self.pick(scope)] if scope and self.chance(.65) else ['literal', self.value(2)]

        def build(depth, scope, operand=False):
            nonlocal identifier
            mine = identifier = 'n%d' % len(sites)
            sites[mine] = None
            plain = operand and not self.screened   # no analysis here, also not through lets
            sites[mine] = expression(mine, depth, scope, plain)
            return mine

        def expression(mine, depth, scope, plain):
            kind = self.below(13) if depth > 0 else 0
            if kind == 0:
                return leaf(scope)
            if kind == 1:
                first = build(depth - 1, scope)
                return ['let', first, build(depth - 1, scope + ['%s.%s' % (name, mine)], plain)]
            if kind == 2:
                return ['tuple', [build(depth - 1, scope) for _ in range(self.below(4))]]
            if kind == 3:
                choice, number, _ = self.choice()
                return ['case', choice, number, build(depth - 1, scope)]
            if kind == 4:
                return ['get', build(depth - 1, scope, True), build(depth - 1, scope, True)]
            if kind == 5:
                return ['length', build(depth - 1, scope, True)]
            if kind in (6, 7):
                left = build(depth - 1, scope, True)
                return ['prim', self.pick(('add', 'sub', 'compare')), [left, left if self.chance(.12) else build(depth - 1, scope, True)]]
            if kind in (8, 9):
                callees = later + [(name, parameters)] * self.chance(.25)
                if not callees:
                    return leaf(scope)
                callee, places = self.pick(callees)
                return ['call', callee, [build(depth - 1, scope) for _ in places]]
            if plain or not (self.ruled or self.fault(.1)):
                return leaf(scope)
            choice = self.pick(list(self.counts))
            count = self.counts[choice]
            subject = build(depth - 1, scope)
            numbers = [j for j in range(count) if self.chance(.7)]
            if self.chance(.3):
                numbers.reverse()
            if self.fault(.04):
                numbers.append(self.pick((0, count)))
            arms = [[j, build(depth - 1, scope + ['%s.%s.b%d' % (name, mine, at)])] for at, j in enumerate(numbers)]
            covered = len(set(numbers)) >= count
            otherwise = None if covered and self.chance(.7) or self.fault(.05) else build(depth - 1, scope)
            return ['case_of', subject, 'nope' if self.fault(.02) else choice, arms, otherwise]

        def pattern(depth, bound, rule):
            if depth <= 0 or self.chance(.4):
                variable = 'x0' if bound and self.fault(.04) else 'x%d' % len(bound)
                bound.append('%s.r%d.%s' % (name, rule, variable))
                return ['var', variable]
            choice, number, _ = self.choice()
            return ['con', choice, number, [] if self.chance(.35) else [pattern(depth - 1, bound, rule)]]

        identifier = None
        if name == 'd' or not self.ruled and not self.fault(.1) or self.chance(.35):
            return {'parameters': parameters, 'root': build(4, ['%s.%s' % (name, p) for p in parameters]), 'sites': sites}
        rules = []
        for rule in range(0 if self.fault(.05) else 1 + self.below(4)):
            bound = []
            simple = self.chance(.25)
            patterns = [pattern(0 if simple else 3, bound, rule) for _ in parameters]
            if self.fault(.03):
                patterns.pop()
            rules.append({'patterns': patterns, 'body': build(3, sorted(set(bound)))})
        return {'parameters': parameters, 'rules': rules, 'sites': sites}

    def loop(self):
        """A definition that calls itself in whole-result position until its first argument is zero."""
        step = self.pick((['prim', 'add', ['acc', 'n2']], ['prim', 'sub', ['acc', 'n2']], ['tuple', ['acc', 'n2']], ['case', 'option', 1, 'acc']))
        used = ['n2'] if 'n2' in json.dumps(step) else []
        sites = {'top': ['case_of', 'test', 'order', [[2, 'again']], 'done'], 'test': ['prim', 'compare', ['n0', 'zero']],
                 'n0': ['local', 'w.n'], 'zero': ['literal', self.label(0)], 'done': ['local', 'w.t'],
                 'again': ['call', 'w', ['less', 'step']], 'less': ['prim', 'sub', ['n1', 'one']], 'n1': ['local', 'w.n'],
                 'one': ['literal', self.label(1)], 'step': step, 'acc': ['local', 'w.t']}
        sites.update({place: ['local', 'w.n'] for place in used})
        return {'parameters': ['n', 't'], 'root': 'top', 'sites': sites}

    def document(self):
        shapes = [('d', ['p']), ('f', ['a', 'b']), ('g', ['c']), ('k', ['q', 'r', 's'])][:1 + self.below(4)]
        definitions = {}
        looped = self.ruled and self.chance(.2)
        for at, (name, parameters) in enumerate(shapes):
            definitions[name] = self.definition(name, parameters, shapes[at + 1:] + [('w', ['n', 't'])] * looped)
        if looped:
            definitions['w'] = self.loop()
        sites = [(name, key, expression[0]) for name, d in definitions.items() for key, expression in d['sites'].items()]
        priced = [s for s in sites if s[2] not in STRUCTURAL]

        def place(among):
            name, key, _ = self.pick(among)
            return [name, key, 1 + self.below(3)]
        entry = ['d', 'entry', 1]
        selection = place(priced) if priced and self.chance(.8) else entry
        if self.fault(.1):
            selection = self.pick((place(sites), ['d', 'nowhere', 1], entry[:2] + [0]))
        structural = [s for s in sites if s[2] in STRUCTURAL] + [(name, 'entry', 'entry') for name in definitions if name != 'd']
        if structural and self.chance(.03):
            selection = place(structural)   # refused for linked-exact only
        schedule = 'no-external-interruption'
        if self.chance(.2):
            schedule = {'selection': place(priced) if priced and self.chance(.9) else entry, 'after': self.pick(('before-quote', 'hold', 'commit')), 'cause': 'timer'}
        declarations = [[name, count] for name, count in DECLARED.items()]
        if self.fault(.05):
            declarations.append(self.pick((['ch', 3], ['one', 2], ['option', 2])))
        if not self.faulty and self.chance(.2):
            declarations = DECLARED         # the other form that a document may use
        grant = {'W': 400, 'C': 150}
        if self.chance(.45):
            grant = {'W': self.below(140), 'C': self.pick((self.below(6), self.below(40), 150))}
        if self.fault(.03):
            grant = self.pick(({}, {'W': 5}, {'C': 5}))
        given = self.value(3)
        for _ in range(self.below(3) * self.chance(.4)):
            self.value(3)   # may stay unreached: the pool has entries that no root leads to
        return {'batch': 'random', 'start': 'R', 'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B', 'descriptors': {'canonical': 'K', 'hash': 'H', 'profile': 'a3b-pair' if self.ruled else 'a3a-pair'}, 'export': 'b', 'program': 'P', 'schedule': schedule, 'scope': 'serial-root'},
                'pool': self.pool, 'admissions': {'h': given}, 'offered': ['zz' if self.fault(.02) else 'h'], 'grant': grant, 'declarations': declarations,
                'program': {'entry': 'd', 'definitions': definitions}, 'selection': selection,
                'builtin_pool': [self.pick(list(self.pool)) for _ in range(self.below(3))]}


def at_the_limits():
    """(name, bytes) of small programs at a limit of the reader or of the walks, and one step beyond."""
    def start(pool, sites=None, given='zero', builtin_pool=(), more=None):
        return {'batch': 'limit', 'start': 'L', 'context': {'admission': 'A', 'admission_map': 'M', 'build': 'B', 'descriptors': {'canonical': 'K', 'hash': 'H', 'profile': 'a3b-pair'}, 'export': 'b', 'program': 'P', 'schedule': 'no-external-interruption', 'scope': 'serial-root'},
                'pool': pool, 'admissions': {'h': given}, 'offered': ['h'], 'grant': {'W': 9, 'C': 9}, 'declarations': [], 'selection': ['d', 'entry', 1], 'builtin_pool': list(builtin_pool),
                'program': {'entry': 'd', 'definitions': {'d': {'parameters': ['p'], 'root': 'n', 'sites': sites or {'n': ['literal', 'zero']}}, **(more or {})}}}
    for visits in (99_999, 100_000, 100_001):       # the input with its fields, and the literal
        yield '%d visits' % visits, text(start({'zero': 0, 'wide': ['tuple', ['zero'] * (visits - 2)]}, given='wide'))
        pool = {'zero': 0, **{'k%d' % i: i for i in range(1, visits)}}
        yield '%d reserved labels' % visits, text(start(pool, builtin_pool=pool))
    for size in (8_000_000, 8_000_001):
        document = text(start({'zero': 0}))
        yield '%d bytes' % size, document + b' ' * (size - len(document))
    for deep in (27, 28, 29):                       # 8 + 2 * deep arrays and objects are open at once, and 64 may be
        pattern = ['var', 'x']
        for _ in range(deep):
            pattern = ['con', 'option', 1, [pattern]]
        yield 'a pattern %d deep' % deep, text(start({'zero': 0}, sites={'n': ['call', 'f', ['a']], 'a': ['local', 'd.p']}, more={'f': {'parameters': ['q'], 'rules': [{'patterns': [pattern], 'body': 'b'}], 'sites': {'b': ['literal', 'zero']}}}))


def at_random(seed):
    return text(Program(seed).document())
