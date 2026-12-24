#!/usr/bin/env python3
"""Loom as text (PROPOSED, no part of any edition). Text -> document -> text, and the price beside the line.

  loomtext.py doc   PROGRAM.loom          the document (a whole start if the text has `input` and `grant`)
  loomtext.py text  DOCUMENT.json         the text that gives exactly these bytes back
  loomtext.py text  DOCUMENT.json --plain the same program without the old names of its sites
  loomtext.py price PROGRAM.loom [--digits 8]    what each line costs when it is run through once
  loomtext.py paid  PROGRAM.loom RECORD.jsonl    what each line did cost in a run
  loomtext.py sites PROGRAM.loom                 the name of each site and its line
"""
import json, re, sys, unicodedata
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
sys.setrecursionlimit(20000)

class Refused(Exception): pass
def refuse(line, words): raise Refused(f'line {line}: {words}')

KEYS = {'let', 'if', 'then', 'else', 'case', 'of', 'is', 'not', 'const'}
FUNS = {'compare': 2, 'length': 1, 'divmod': 2, 'shl': 2, 'shr': 2, 'and': 2, 'or': 2, 'xor': 2}
SIGNS = {'+': 'add', '-': 'sub', '*': 'mul'}
OLD = {'add', 'sub', 'compare'}
TESTS = {'<': (0, True), '>=': (0, False), '=': (1, True), '!=': (1, False), '>': (2, True), '<=': (2, False)}
LONGEST = 400                                  # signs in the name of a site; each step inward adds some
BUILTIN = {'option': 2, 'order': 3, 'truth': 2}
PLAIN = re.compile(r'[A-Za-z_][A-Za-z0-9_]*\Z')
TOKEN = re.compile(r"""(?P<skip>[ ]+|\#.*)|(?P<bin>0b[01]+)(?![A-Za-z0-9_])|(?P<num>[0-9]+)(?![A-Za-z0-9_])
  |(?P<name>[A-Za-z_][A-Za-z0-9_]*|'(?:[^']|'')+')(?:\.(?P<tag>[0-9]+)(?![A-Za-z0-9_.]))?
  |(?P<sym>->|<=|>=|!=|[-+*=<>()\[\],;:])""", re.X)
HINTS = {'−': '-', '⟨': '<', '⟩': '>', '→': '->', '≤': '<=', '≥': '>=', '≠': '!=', '·': '*', '×': '*',
         '"': "'", '/': 'divmod(a, b)[0]', '%': 'divmod(a, b)[1]', '{': '(', '}': ')'}

class Tok:
    __slots__ = 'kind text tag line col first glued'.split()
    def __init__(self, *a): self.kind, self.text, self.tag, self.line, self.col, self.first, self.glued = a

def tokens(text):
    if text.startswith('\ufeff'): refuse(1, 'the file begins with a byte order mark, which nobody sees; save it as UTF-8 without one')
    out = []
    lines = text.replace('\r\n', '\n').split('\n')
    for n, line in enumerate(lines, 1):
        for c in line:                         # also in comments: nothing may look other than it is
            if c != ' ' and unicodedata.category(c)[0] in 'CZ':
                refuse(n, 'there is a tab; use blanks, because columns count' if c == '\t' else
                       f'there is a character that one cannot see, U+{ord(c):04X}; take it out')
        at, first, end = 0, True, -1
        while at < len(line):
            m = TOKEN.match(line, at)
            if not m:
                c = line[at]
                if c.isdigit(): refuse(n, 'a name cannot begin with a digit')
                if c == '.' and out and out[-1].kind == 'num': refuse(n, 'there are only whole numbers, no fractions')
                refuse(n, f'{c} is not a sign of Loom' + (f'; write {HINTS[c]}' if c in HINTS else ''))
            at = m.end()
            if m['skip']: continue
            kind = m.lastgroup if m.lastgroup != 'tag' else 'name'
            word, tag = m[kind], m['tag']
            if kind == 'num' and len(word) > 1 and word[0] == '0': refuse(n, f'{word} has a zero in front; write {int(word)}')
            if tag and len(tag) > 1 and tag[0] == '0': refuse(n, f'.{tag} has a zero in front')
            if kind == 'name' and word[0] == "'":
                kind, word = 'quoted', word[1:-1].replace("''", "'")
                if '\\' in word: refuse(n, 'a name cannot have a backslash')
            out.append(Tok(kind, word, None if tag is None else int(tag), n, m.start() + 1, first, m.start() == end))
            first, end = False, m.end()
    out.append(Tok('end', '', None, len(lines), 1, True, False))
    return out

class Node:
    """An expression: op, parts, and its line. label is a name given by the writer."""
    def __init__(self, op, line, parts=(), **more):
        self.op, self.line, self.parts, self.label = op, line, list(parts), None
        self.__dict__.update(more)
def same(a, b):
    keys = [{k: v for k, v in x.__dict__.items() if k not in ('line', 'parts')} for x in (a, b)]
    return keys[0] == keys[1] and len(a.parts) == len(b.parts) and all(map(same, a.parts, b.parts))
def ends_in_choice(n):
    while n.op == 'let': n = n.parts[1]
    return n.op == 'look'

class Reader:
    def __init__(self, toks): self.t, self.i = toks, 0
    @property
    def now(self): return self.t[self.i]
    def take(self): self.i += 1; return self.t[self.i - 1]
    def at(self, *words): return self.now.kind in ('sym', 'name') and self.now.tag is None and self.now.text in words
    def top(self): return self.now.kind == 'end' or self.now.first and self.now.col == 1
    def said(self, t=None):
        t = t or self.now
        return 'the end of the text' if t.kind == 'end' else t.text + ('' if t.tag is None else f'.{t.tag}')
    def want(self, word, why):
        if not self.at(word) or self.top():
            t = self.now if not self.top() else self.t[max(self.i - 1, 0)]
            refuse(t.line, f'expected {word} {why}, ' + (f'found {self.said()}' if not self.top() else 'but the line ends'))
        return self.take()
    def named(self, what):
        t = self.now
        if t.kind not in ('name', 'quoted') or t.tag is not None or self.top(): refuse(t.line, f'expected {what}, found {self.said()}')
        if t.kind == 'name' and (t.text in KEYS or t.text in FUNS): refuse(t.line, f"{t.text} is a word of Loom; choose another name for {what}")
        return self.take()

    # ---- what stands in several lines: let, if, case
    def below(self, s, what):
        """The next part has to begin a line in the column of s, or follow a semicolon."""
        if self.at(';'): self.take(); return
        t = self.now
        if self.top() or self.at(')', ',', '>', ']') or not t.first: refuse(s.line, what)
        if t.col != s.col: refuse(t.line, f'this line belongs to the {s.text} of line {s.line}, so it has to begin in the same column ({s.col}, not {t.col})')
    def block(self, after_else=None):
        s = self.now
        nxt = self.t[self.i + 1] if s.kind != 'end' else s
        if s.kind in ('name', 'quoted') and nxt.kind == 'sym' and nxt.text == ':' and self.t[self.i + 2].text in ('if', 'case') and self.t[self.i + 2].kind == 'name':
            label = self.named('a site'); self.take()
            n = self.choose(label, None); n.label = label.text; return n
        if self.at('let'):
            self.take(); name = self.named('the value'); self.want('=', f'after let {name.text}')
            value = self.block()
            self.below(s, f'the let of {name.text} has no line below it that uses it')
            return Node('let', s.line, [value, self.block()], name=name.text, quoted=name.kind == 'quoted')
        if self.at('if', 'case'): return self.choose(s, after_else)
        return self.sum()
    def choose(self, s, after_else):
        if self.take().text == 'case': return self.cases(s)
        subject = self.sum(); t = self.now; arm = None
        if self.at(*TESTS) and not t.first:
            self.take(); number, yes = TESTS[t.text]
            if self.at('='): refuse(t.line, 'write = once')
            subject = Node('prim', t.line, [subject, self.sum()], name='compare'); choice = 'order'
        elif self.at('is'):
            self.take(); yes = not self.at('not')
            if not yes: self.take()
            c = self.take()
            if c.tag is None: refuse(c.line, 'after is stands one case of a choice, such as truth.1')
            choice, number = c.text, c.tag
            if yes and self.at('(') and self.now.glued: self.take(); arm = self.named('the content'); self.want(')', 'after the name of the content')
        else: refuse(s.line, 'after if stands a comparison (= != < <= > >=) or `is` with a case, found ' + self.said())
        if self.at('and', 'or') or self.at(*TESTS): refuse(t.line, f'an if asks one question, and here a second begins with {self.now.text}; write a second if')
        self.want('then', 'after the question of the if')
        if self.at('if') and not self.now.first: refuse(self.now.line, 'an if right after then: put it on a line of its own or in parentheses, so that one sees whose the else is')
        then = self.block(); t = self.now
        if self.at('else') and not (self.t[self.i + 1].text == '->' and self.t[self.i + 1].kind == 'sym') and not self.top():
            if t.first and t.col != s.col and t.col != after_else:
                refuse(t.line, f'this else would belong to the if of line {s.line}, but it does not stand in its column ({s.col}); move it, or use parentheses')
            self.take(); rest = self.block(t.col); style = 'if'
        else:
            self.below(s, 'this if has no else, and no line below it says what holds otherwise')
            rest = self.block(); style = 'guard'
        return Node('look', s.line, [subject, *([then, rest] if yes else [rest, then])], choice=choice, arms=[(number, arm and arm.text)], other=True,
                    style=style, steps=['then', 'else'] if yes else ['else', 'then'], rest=1 if yes else 0)
    def cases(self, s):
        subject = self.sum(); choice = None
        if self.at('of'): self.take(); choice = self.named('a choice').text
        n = Node('look', s.line, [subject], arms=[], other=False, style='case', steps=[])
        col = None
        while not self.top():
            t = self.now
            if self.at(';'): t = self.t[self.i + 1]
            elif not t.first or (col or t.col) != t.col: break
            if not (t.kind in ('name', 'quoted') and (t.tag is not None or t.text == 'else')): break
            if n.other: refuse(t.line, 'nothing can follow the else of a case')
            if self.at(';'): self.take()
            elif col is None: col = t.col
            self.take(); binder = None
            if t.tag is None: n.other = True; n.steps.append('else')
            else:
                if choice not in (None, t.text): refuse(t.line, f'all cases here are of the choice {choice}, not {t.text}')
                choice = t.text; n.steps.append(str(t.tag))
                if t.tag in [a[0] for a in n.arms]: refuse(t.line, f'{choice}.{t.tag} stands twice in this case')
                if self.at('('): self.take(); binder = self.named('the content').text; self.want(')', 'after the name of the content')
                n.arms.append((t.tag, binder))
            self.want('->', 'after ' + self.said(t)); n.parts.append(self.block())
        if choice is None or not n.steps: refuse(s.line, 'below a case stand lines such as  truth.1 -> ...  or  else -> ...')
        n.choice = choice; return n

    # ---- what stands in one line: signs, calls, brackets
    def sum(self):
        n = self.product(); signs = set()
        while self.at('+', '-') and not self.top():
            t = self.take(); signs.add(t.text)
            if len(signs) == 2: refuse(t.line, '+ and - side by side need parentheses, because 3 - 5 is 0 here: (a - b) + c and (a + c) - b can differ')
            n = Node('prim', t.line, [n, self.product()], name=SIGNS[t.text])
        return n
    def product(self):
        n = self.item()
        while self.at('*') and not self.top(): t = self.take(); n = Node('prim', t.line, [n, self.item()], name='mul')
        return n
    def item(self):
        t = self.now
        if t.kind in ('name', 'quoted') and t.tag is None and self.t[self.i + 1].kind == 'sym' and self.t[self.i + 1].text == ':' and not self.top():
            label = self.named('a site'); self.take(); n = self.item()
            if n.label is not None or n.op == 'let': refuse(t.line, f'{t.text}: names an expression that has a name already')
            n.label = label.text; return n
        n = self.atom()
        while self.at('[') and not self.now.first:
            t = self.take(); n = Node('get', t.line, [n, self.block()]); self.want(']', 'after the position')
        return n
    def several(self, close):
        out = []
        while not self.at(close) or self.top():
            if out: self.want(',', f'or {close}')
            out.append(self.block())
        self.take(); return out
    def atom(self):
        if self.top(): t = self.t[max(0, self.i - 1)]; refuse(t.line, f'an expression is missing after {self.said(t)}')
        t = self.take(); opens = self.at('(') and not self.now.first
        if t.kind == 'bin': refuse(t.line, 'binary digits stand only in a constant, such as  mask = 0b1100')
        if t.kind == 'num': return Node('value', t.line, value=int(t.text))
        if t.kind == 'sym':
            if t.text == '(': n = self.block(); self.want(')', f'for the ( of line {t.line}'); return n
            if t.text == '<': return Node('tuple', t.line, self.several('>'))
            if t.text == '-': refuse(t.line, 'there are no negative numbers')
            refuse(t.line, f'an expression is missing before {t.text}')
        if t.tag is not None:
            if not opens: return Node('value', t.line, value=('case', t.text, t.tag, ()))
            self.take(); n = Node('case', t.line, [self.block()], choice=t.text, number=t.tag); self.want(')', f'after the content of {t.text}.{t.tag}'); return n
        if t.kind == 'name' and t.text == 'const': return Node('const', t.line, name=self.named('a constant').text)
        if t.kind == 'name' and t.text in KEYS: refuse(t.line, f'{t.text} cannot stand here' + ('; put it in parentheses' if t.text in ('if', 'let', 'case') else ''))
        own = t.kind == 'name' and t.text in FUNS
        if not opens:
            if own: refuse(t.line, f'{t.text} needs its operands in parentheses')
            return Node('word', t.line, name=t.text, quoted=t.kind == 'quoted')
        self.take(); parts = self.several(')')
        if not own: return Node('call', t.line, parts, name=t.text)
        if len(parts) != FUNS[t.text]: refuse(t.line, f'{t.text} takes {FUNS[t.text]} operand{"s" * (FUNS[t.text] > 1)}, not {len(parts)}')
        return Node('length', t.line, parts) if t.text == 'length' else Node('prim', t.line, parts, name=t.text)
    def pattern(self):
        t = self.now
        if t.kind in ('name', 'quoted') and t.tag is not None:
            self.take(); inner = []
            if self.at('('): self.take(); inner = [self.pattern()]; self.want(')', 'after the content of the case')
            return ['con', t.text, t.tag, inner]
        return ['var', self.named('a name or a case').text]
    def constant(self):
        t = self.take()
        if t.kind in ('num', 'bin'): return int(t.text, 0 if t.kind == 'bin' else 10)
        if t.kind == 'sym' and t.text == '<':
            out = []
            while not self.at('>'):
                if out: self.want(',', 'or >')
                out.append(self.constant())
            self.take(); return tuple(out)
        if t.tag is not None:
            inner = ()
            if self.at('('): self.take(); inner = self.constant(); self.want(')', 'after the content of the case')
            return ('case', t.text, t.tag, inner)
        if t.kind == 'quoted' or t.kind == 'name' and t.text not in KEYS: return ('see', t.text, t.line)
        refuse(t.line, f'expected a value that is written out, found {self.said(t)}')

def is_case(v): return type(v) is tuple and len(v) == 4 and v[0] == 'case'
def written(v):
    """The label that the tool gives to a value: the value itself, written out."""
    if type(v) is int: return str(v)
    if is_case(v): return f'{quoted(v[1])}.{v[2]}' + ('' if v[3] == () else f'({written(v[3])})')
    return '<' + ', '.join(map(written, v)) + '>'

class Program:
    """One text, read; .doc is its document, .lines says for each site where it stands."""
    def __init__(self, text):
        self.lines, self.sites, self.edition, self.calls = {}, {}, 3, []
        r = self.r = Reader(tokens(text))
        self.defs, self.consts, self.decl, self.one, self.orders, self.old, self.binary = {}, {}, {}, {}, {}, [], {}
        while r.now.kind != 'end': self.item()
        self.build()
    def once(self, t, value):
        if t.text in self.one: refuse(t.line, f'{t.text} stands twice; the first is in line {self.one[t.text][0]}')
        self.one[t.text] = (t.line, value)
    def number(self, what):
        t = self.r.take()
        if t.kind != 'num' or t.first: refuse(t.line, f'expected {what}, a number')
        return int(t.text)
    def item(self):
        r = self.r; t = r.now
        if t.col != 1: refuse(t.line, f'{r.said()} does not fit to the line before; a new definition begins in column 1')
        if t.kind not in ('name', 'quoted') or t.tag is not None: refuse(t.line, f'a line that begins in column 1 is a definition, a constant or a line such as choice or input, not {r.said()}')
        r.take()
        if r.at('('): self.definition(t)
        elif r.at('='):
            r.take()
            if r.now.kind == 'bin': self.binary[t.text] = r.now.text[2:][::-1]
            v = r.constant()
            if t.text in self.consts: refuse(t.line, f'the constant {t.text} stands twice')
            self.consts[t.text] = (v, t.line)
        elif t.kind == 'quoted': refuse(t.line, 'after a name in column 1 stands ( or =')
        elif t.text == 'choice':
            c = r.named('the choice'); n = self.number('the number of its cases')
            if c.text in self.decl or c.text in BUILTIN: refuse(t.line, f'the choice {c.text} exists already')
            self.decl[c.text] = n
        elif t.text == 'edition':
            self.once(t, None); self.edition = self.number('3 or 4')
            if self.edition not in (3, 4): refuse(t.line, 'this tool knows edition 3 and edition 4')
        elif t.text == 'rules':
            f = r.named('the definition'); r.want('(', 'after its name'); names = self.names(); self.new(f, t.line, names, True)
        elif t.text == 'entry': self.once(t, r.named('the definition').text)
        elif t.text == 'input': self.once(t, r.constant())
        elif t.text == 'grant': self.once(t, {'W': self.number('the work'), 'C': self.number('the construction')})
        elif t.text == 'start': self.once(t, [r.named('the batch').text, r.named('the start').text])
        elif t.text == 'select':
            self.once(t, [r.named('a definition').text, r.named('a site').text if not r.at('entry') else r.take().text, self.number('the visit')])
        elif t.text == 'builtin': self.old = self.listed()
        elif t.text == 'order':
            r.want('of', 'after order'); f = r.named('what is ordered').text
            if r.at('('): r.take(); r.want(')', 'after ('); f += '()'
            r.want(':', 'before the names'); self.orders[f] = (self.listed(), t.line)
        else: refuse(t.line, f'{t.text} in column 1 begins nothing that I know; a definition is written {t.text}(x) = ..., a constant {t.text} = ...')
        if not r.top(): refuse(r.now.line, f'{r.said()} does not fit to what stands before it')
    def listed(self):
        out = []
        while not self.r.top(): out.append(self.r.take().text)
        return out
    def names(self):
        out = []
        while not self.r.at(')'):
            if out: self.r.want(',', 'or )')
            out.append(self.r.named('a parameter').text)
        self.r.take(); return out
    def new(self, f, line, params, rules):
        if f.kind == 'name' and f.text in FUNS | dict.fromkeys(KEYS): refuse(line, f'{f.text} is a word of Loom; choose another name for the definition')
        if f.text in self.defs: refuse(line, f'the definition {f.text} stands already in line {self.defs[f.text]["line"]}')
        if not params: refuse(line, f'{f.text} has no parameter, and a call has at least one operand; for a constant write {f.text} = ...')
        if len(set(params)) < len(params): refuse(line, f'two parameters of {f.text} have the same name')
        self.defs[f.text] = {'line': line, 'params': params, 'rules': [] if rules else None, 'root': None}
    def definition(self, f):
        r = self.r; r.take(); heads = []
        while not r.at(')'):
            if heads: r.want(',', 'or )')
            heads.append(r.pattern())
        r.take(); known = self.defs.get(f.text); plain = all(p[0] == 'var' for p in heads)
        r.want('=', f'after the parameters of {f.text}')
        if known is None:
            self.new(f, f.line, [p[1] for p in heads] if plain else [f'p{i + 1}' for i in range(len(heads))], not plain)
        elif known['rules'] is None: refuse(f.line, f'{f.text} takes everything in line {known["line"]} already, so this line would never be used' if not plain else f'{f.text} stands already in line {known["line"]}')
        d = self.defs[f.text]; body = r.block()
        if d['rules'] is None: d['root'] = body; return
        if len(heads) != len(d['params']): refuse(f.line, f'{f.text} has {len(d["params"])} parameters in line {d["line"]}, and {len(heads)} here')
        seen = []
        def names(p):
            if p[0] == 'var': seen.append(p[1])
            for q in p[3] if p[0] == 'con' else (): names(q)
            if p[0] == 'con': self.choice(p[1], p[2], f.line)
        d.setdefault('late', []).append(lambda: [names(p) for p in heads])
        for p in heads: self.vars(p, seen)
        twice = {x for x in seen if seen.count(x) > 1}
        if twice: refuse(f.line, f'{min(twice)} stands twice on the left; a rule cannot ask whether two values are equal')
        d['rules'].append((heads, body, seen[:], f.line)); seen.clear()
    def vars(self, p, seen):
        if p[0] == 'var': seen.append(p[1])
        else: [self.vars(q, seen) for q in p[3]]

    # ---- values and labels
    def choice(self, c, k, line):
        n = self.decl.get(c, BUILTIN.get(c))
        if n is None: refuse(line, f'the choice {c} is not declared; write  choice {c} 2  with the number of its cases')
        if k >= n: refuse(line, f'{c} has {n} case{"s" * (n != 1)}, counted from 0, so there is no {c}.{k}')
        return n
    def resolve(self, v, line, inside=()):
        if type(v) is int: return v
        if is_case(v): self.choice(v[1], v[2], line); return (*v[:3], self.resolve(v[3], line, inside))
        if len(v) == 3 and v[0] == 'see':
            if v[1] not in self.consts: refuse(line, f'there is no constant {v[1]}')
            if v[1] in inside: refuse(line, f'the constant {v[1]} contains itself')
            return self.resolve(*self.consts[v[1]], (*inside, v[1]))
        return tuple(self.resolve(x, line, inside) for x in v)
    def label(self, v, line):
        """The label of the value v. A value that has none gets itself, written out."""
        if v in self.labels: return self.labels[v]
        k = written(v)
        if k in self.pool: refuse(line, f"the constant '{k}' holds another value than {k}")
        if type(v) is int: self.pool[k] = v
        elif is_case(v): x = self.label(v[3], line); self.pool[k] = ['case', v[1], self.choice(v[1], v[2], line), v[2], x]
        else: x = [self.label(y, line) for y in v]; self.pool[k] = ['tuple', x]
        self.labels[v] = k; return k

    # ---- names of sites, and the document
    def build(self):
        self.pool, self.labels = {}, {}
        for k, (v, line) in self.consts.items():
            v = self.resolve(v, line)
            if v in self.labels: refuse(line, f'{k} and {self.labels[v]} are the same value; a value has one name')
            self.labels[v] = k; self.pool[k] = None
        for k, (v, line) in self.consts.items():
            v = self.resolve(v, line)
            self.pool[k] = ['natural', len(self.binary[k]), self.binary[k]] if k in self.binary else v if type(v) is int else ['case', v[1], self.choice(v[1], v[2], line), v[2], self.label(v[3], line)] if is_case(v) else ['tuple', [self.label(x, line) for x in v]]
        self.slots = self.orders.pop('definitions', (['parameters', 'root', 'sites'], 0))
        if sorted(self.slots[0]) != ['parameters', 'root', 'sites']: refuse(self.slots[1], 'order of definitions: here stand the words parameters root sites')
        out = {f: self.define(f, d) for f, d in self.defs.items()}
        line, entry = self.one.get('entry', (1, 'main'))
        if entry not in out: refuse(line, f'there is no definition {entry} to begin with' + ('; write one, or a line  entry f' if 'entry' not in self.one else ''))
        if 'root' not in out[entry] or len(out[entry]['parameters']) != 1: refuse(self.defs[entry]['line'], f'{entry} is where the program begins, so it takes one input and has no rules; several values come as one tuple')
        for k in self.old:
            if k not in self.pool: refuse(1, f'builtin names {k}, which is no constant')
        self.doc = self.ordered('program', {'entry': entry, 'definitions': out})
        doc = {'program': self.doc, 'declarations': [list(x) for x in self.decl.items()], 'builtin_pool': self.old, 'pool': self.pool}
        self.entry = entry
        if 'input' in self.one or 'grant' in self.one or 'start' in self.one:
            for k, x in (('input', '<3, 4>'), ('grant', '10000 1000')):
                if k not in self.one: refuse(1, f'a run needs a line {k}, such as  {k} {x}')
            line, v = self.one['input']; k = self.label(self.resolve(v, line), line)
            batch, start = self.one.get('start', (0, ['mine', 'program']))[1]
            doc = {'batch': batch, 'start': start, 'context': context('a4-pair' if self.edition == 4 else 'a3b-pair'),
                   'pool': self.pool, 'admissions': {'input': k}, 'offered': ['input'], 'grant': self.one['grant'][1],
                   'declarations': doc['declarations'], 'program': doc['program'], 'selection': self.one.get('select', (0, [entry, 'entry', 1]))[1], 'builtin_pool': self.old}
        self.doc = self.ordered('document', doc)
        if self.orders: k, (_, line) = self.orders.popitem(); refuse(line, f'order of {k}: there is nothing of this name')
    def ordered(self, what, d):
        if what not in self.orders: return d
        names, line = self.orders.pop(what)
        if sorted(names) != sorted(d): refuse(line, f'order of {what}: these are not its names: ' + ', '.join(sorted(set(names) ^ set(d))[:4]))
        return {k: d[k] for k in names}
    def define(self, f, d):
        sites = {}; self.at_f = f; self.binders = set(d['params'])
        if d['rules'] is None:
            top = self.place(d['root'], 'body', {p: [p] for p in d['params']}, sites, [0], f)
            out = {'parameters': d['params'], 'root': top}
        else:
            for late in d.get('late', ()): late()
            if not d['rules']: refuse(d['line'], f'{f} has no rules; write lines such as  {f}(...) = ...')
            self.binders |= {x for r in d['rules'] for x in r[2]}
            out = {'parameters': d['params'], 'rules': [{'patterns': heads, 'body': self.place(body, f'rule-{i}', {k: [f'r{i}.{x}'] for x in seen for k in (x, f'r{i}.{x}')}, sites, [0], f)}
                   for i, (heads, body, seen, _) in enumerate(d['rules'])]}
        out['sites'] = self.ordered(f + '()', sites)
        return {k: out[k] for slot in self.slots[0] for k in ((slot, 'rules') if slot == 'root' else (slot,)) if k in out}
    def place(self, n, pos, env, sites, guards, f):
        """Writes the sites of n. pos is its place by rule; a name given by the writer replaces it for all that is inside."""
        if n.op == 'let': name = n.name
        elif n.op == 'look' and n.style == 'guard': guards[0] += 1; name = n.label or f'{pos}-if{guards[0]}'
        else: name = n.label or pos
        if not name or '.' in name or name == 'entry': refuse(n.line, f'a site cannot be called {name or "nothing"}')
        if name in sites or name in self.defs[f]['params']:
            where = f'the site of line {self.lines[f, name]}' if name in sites else 'a parameter'
            refuse(n.line, f'{name} is {where} already; each name stands for one thing in {f}' + (', and body is my name for all that stands after the =' if name == 'body' else ''))
        if len(name) > LONGEST: refuse(n.line, f'this stands too deep for a name by rule ({len(name)} signs); give a name to something around it, with let or with  name:( ... )')
        sites[name] = None; self.lines[f, name] = n.line; self.sites[f, name] = n
        sub = lambda m, step, e=env: self.place(m, step if step[0] != '-' else name + step, e, sites, [0], f)
        kind = {'prim': 'operand', 'get': 'tuple or a position', 'length': 'operand'}.get(n.op)
        if kind and any(map(ends_in_choice, n.parts)): refuse(n.line, f'an if or a case cannot be an {kind} here; give it a name with let in a line before'.replace('an tuple', 'a tuple'))
        if n.op == 'let':
            if name in self.binders and not n.quoted: refuse(n.line, f'{name} is a name on the left of {f} already; choose another')
            first = sub(n.parts[0], '-is')
            if name in env and not n.quoted: refuse(n.line, f'{name} means something else already here')
            site = ['let', first, self.place(n.parts[1], pos, {**env, name: [name]}, sites, guards, f)]
        elif n.op == 'look':
            self.choice(n.choice, 0, n.line)
            for k, _ in n.arms: count = self.choice(n.choice, k, n.line)
            subject = sub(n.parts[0], '-look'); done = []
            for i, (m, step) in enumerate(zip(n.parts[1:], n.steps)):
                e = env
                if i < len(n.arms) and n.arms[i][1]:
                    b = n.arms[i][1]
                    if b in env or b in self.binders: refuse(m.line, f'{b} means something else already here; choose another name for the content')
                    e = {**env, b: [f'{name}.b{i}']}
                done.append(self.place(m, pos, e, sites, guards, f) if n.style == 'guard' and i == n.rest else sub(m, '-' + step, e))
            if not n.other and len(n.arms) < count: refuse(n.line, f'{n.choice} has {count} cases, but only {len(n.arms)} stand here; add the others, or a line  else -> ...')
            site = ['case_of', subject, n.choice, [[k, b] for (k, _), b in zip(n.arms, done)], done[-1] if n.other else None]
        elif n.op == 'value': self.whole(n); site = ['literal', self.label(n.value, n.line)]
        elif n.op == 'const':
            if n.name not in self.consts and n.name not in self.pool: refuse(n.line, f'there is no constant {n.name}')
            site = ['literal', n.name]
        elif n.op == 'word': site = self.word(n, env, f)
        elif n.op == 'prim':
            if n.name not in OLD and self.edition < 4: refuse(n.line, f'{"*" if n.name == "mul" else n.name} came with edition 4; write a line  edition 4')
            a, b = n.parts
            site = ['prim', n.name, [sub(a, '-left')]]
            own = [m.name if m.op == 'let' else m.label for m in (a, b)]
            if own[0] and own[0] == own[1]:        # one name in both places is one site, which runs twice
                if not same(a, b): refuse(n.line, f'{own[0]} names two different expressions')
                site[2] *= 2
            else: site[2].append(sub(b, '-right'))
        elif n.op == 'get': site = ['get', sub(n.parts[0], '-of'), sub(n.parts[1], '-at')]
        elif n.op == 'length': site = ['length', sub(n.parts[0], '-of')]
        elif n.op == 'tuple': site = ['tuple', [sub(m, f'-{i}') for i, m in enumerate(n.parts)]]
        elif n.op == 'case': self.choice(n.choice, n.number, n.line); site = ['case', n.choice, n.number, sub(n.parts[0], '-in')]
        else:
            if n.name not in self.defs: refuse(n.line, f'there is no definition {n.name}')
            want = len(self.defs[n.name]['params'])
            if len(n.parts) != want: refuse(n.line, f'{n.name} takes {want} operand{"s" * (want > 1)}, not {len(n.parts)}')
            site = ['call', n.name, [sub(m, f'-{i}') for i, m in enumerate(n.parts)]]
        sites[name] = site; return name
    def whole(self, n):
        if is_case(n.value): self.choice(n.value[1], n.value[2], n.line)
    def word(self, n, env, f):
        path = [p for ps in env.values() for p in ps if p == n.name] or env.get(n.name) if n.quoted else env.get(n.name)
        if path and not n.quoted and n.name in self.consts: refuse(n.line, f"{n.name} is a constant and a name of {f}; write  const {n.name}  or  '{path[0]}'")
        if path: return ['local', f'{f}.{path[0]}']
        if n.name in self.consts and not n.quoted: return ['literal', n.name]
        refuse(n.line, f'{n.name} has no meaning here' + (f'; it is a definition, so write {n.name}(...)' if n.name in self.defs else '; it is no parameter, no let above this line, and no constant'))

def context(profile):
    return {'admission': 'A0', 'admission_map': 'M0', 'build': 'B0', 'descriptors': {'canonical': 'K0', 'hash': 'H0', 'profile': profile},
            'export': 'b', 'program': 'P0', 'schedule': 'no-external-interruption', 'scope': 'serial-root'}
def raw(x): return json.dumps(x, ensure_ascii=False, separators=(',', ':'))

# -------------------------------------------------------------- document -> text
WIDTH = 96
def quoted(name, bare=True):
    if bare and PLAIN.match(name) and name not in KEYS and name not in FUNS: return name
    return "'" + name.replace("'", "''") + "'"

class Writer:
    def __init__(self, doc, plain):
        self.doc, self.plain, self.pool, self.flat_memo = doc, plain, doc['pool'], {}
    def text(self):
        doc, out = self.doc, []; pr = doc['program']; ops = {s[1] for d in pr['definitions'].values() for s in d['sites'].values() if s[0] == 'prim'}
        profile = doc.get('context', {}).get('descriptors', {}).get('profile')
        if ops - OLD or profile == 'a4-pair': out.append('edition 4')
        if 'batch' in doc and [doc['batch'], doc['start']] != ['mine', 'program']: out.append(f'start {quoted(doc["batch"])} {quoted(doc["start"])}')
        out += [f'choice {quoted(c)} {n}' for c, n in doc['declarations']]
        if pr['entry'] != 'main': out.append('entry ' + quoted(pr['entry']))
        if doc['builtin_pool']: out.append('builtin ' + ' '.join(quoted(x) for x in doc['builtin_pool']))
        tail = [f'input {self.value(doc["admissions"]["input"])}', 'grant {W} {C}'.format(**doc['grant'])] if 'batch' in doc else []
        if tail and doc['selection'] != [pr['entry'], 'entry', 1]: tail.append('select {} {} {}'.format(*map(quoted, doc['selection'][:2]), doc['selection'][2]))
        defs = [self.define(f, d) for f, d in pr['definitions'].items()]
        for every in (False, True):              # constants that the tool would name so by itself are left out, if the pool keeps its order
            rows = [f'{quoted(k)} = {self.constant(k)}' for k in self.pool if every or k != written(self.meant(k))]
            text = '\n\n'.join(x for x in ('\n'.join(out), *defs, '\n'.join(rows), '\n'.join(tail)) if x) + '\n'
            if self.plain or raw(Program(text).doc['pool']) == raw(self.pool): break
        if self.plain: return text
        slots = {tuple('root' if k == 'rules' else k for k in d) for d in pr['definitions'].values()}; lines = []
        if slots != {('parameters', 'root', 'sites')} and len(slots) == 1: lines.append('order of definitions: ' + ' '.join(*slots))
        new = Program(text).doc; mine = new['program']['definitions']
        for f, d in pr['definitions'].items():
            if f in mine and list(mine[f]['sites']) != list(d['sites']) and set(mine[f]['sites']) == set(d['sites']): lines.append(f'order of {quoted(f)}(): ' + ' '.join(map(quoted, d['sites'])))
        if list(new['program']) != list(pr): lines.append('order of program: ' + ' '.join(pr))
        if list(new) != list(doc): lines.append('order of document: ' + ' '.join(doc))
        if lines: text += '\n' + '\n'.join(lines) + '\n'
        if raw(Program(text).doc) != raw(doc): raise Refused('this document has something that the text cannot say: ' + differ(doc, Program(text).doc))
        return text
    def meant(self, k, inside=()):
        v = self.pool[k]
        if k in inside: raise Refused(f'the pool entry {k} contains itself')
        if type(v) is int: return v
        if v[0] == 'tuple': return tuple(self.meant(x, (*inside, k)) for x in v[1])
        if v[0] == 'case': return ('case', v[1], v[3], self.meant(v[4], (*inside, k)))
        return int(v[2][::-1], 2)
    def value(self, k): return quoted(k) if k != written(self.meant(k)) else written(self.meant(k))
    def constant(self, k):
        v = self.pool[k]
        if type(v) is int: return str(v)
        if v[0] == 'tuple': return '<' + ', '.join(map(self.value, v[1])) + '>'
        if v[0] == 'case': return f'{quoted(v[1])}.{v[3]}' + ('' if self.meant(v[4]) == () else f'({self.value(v[4])})')
        return '0b' + v[2][::-1]
    def define(self, f, d):
        self.f, self.sites, self.names = f, d['sites'], {}
        reads = {s[1][len(f) + 1:] for s in self.sites.values() if s[0] == 'local'}
        ruled = 'rules' in d; self.flat_memo = {}
        variables = [x for r in d['rules'] for p in r['patterns'] for x in leaves(p)] if ruled else []
        lets = {s for s, x in self.sites.items() if x[0] == 'let'}
        taken = set(d['parameters']) | (lets if self.plain else set(self.sites)) | set(variables) | set(self.pool)
        self.names = {p: quoted(p, not ruled and p not in self.pool) for p in d['parameters']}
        self.names.update({s: quoted(s, s not in self.pool and s not in variables) for s, x in self.sites.items() if x[0] == 'let'})
        for s, x in self.sites.items():
            for i, (_, b) in enumerate(x[3] if x[0] == 'case_of' else ()):
                if f'{s}.b{i}' in reads:
                    n = next(v for v in ('v', *(f'v{j}' for j in range(2, 99999))) if v not in taken); taken.add(n); self.names[f'{s}.b{i}'] = n
        self.locals = set(d['parameters']) | lets | set(variables) | {n for p, n in self.names.items() if '.b' in p}; head = quoted(f)
        if not ruled: return self.join(f'{head}({", ".join(map(quoted, d["parameters"]))}) =', self.block(d['root'], 'body', 2, [0]))
        out = []
        easy = d['parameters'] == [f'p{i + 1}' for i in range(len(d['parameters']))]
        if not easy or not d['rules'] or all(p[0] == 'var' for p in d['rules'][0]['patterns']): out.append(f'rules {head}({", ".join(map(quoted, d["parameters"]))})')
        for i, r in enumerate(d['rules']):
            for p in r['patterns']:
                for x in leaves(p): self.names[f'r{i}.{x}'] = quoted(x) if x not in (lets if self.plain else self.sites) and x not in self.pool else quoted(f'r{i}.{x}', False)
            out.append(self.join(f'{head}({", ".join(map(pattern, r["patterns"]))}) =', self.block(r['body'], f'rule-{i}', 2, [0])))
        return '\n'.join(out)
    def join(self, head, lines):
        return f'{head} {lines[0].strip()}' if len(lines) == 1 and len(head) + len(lines[0]) < WIDTH else '\n'.join([head, *lines])

    # one expression, in one line. level 0: anything, 1: a sum, 2: a factor, 3: after a label, 4: before [
    def lab(self, s, want): return '' if self.plain or s == want else quoted(s) + ':'
    def flat(self, s, pos, level=0):
        x = self.sites[s]; op = x[0]; lab = '' if op in ('let', 'case_of') else self.lab(s, pos)
        base = pos if self.plain else s
        inside = lab and level == 4            # f:(t:x)[i], because a name reaches to the end of the brackets
        if lab: level = 3
        mine = lambda t, step, lv=0: self.flat(t, base + step, lv)
        if op == 'local': t = self.names.get(x[1][len(self.f) + 1:])
        elif op == 'literal':
            v = self.meant(x[1]); easy = type(v) is int or is_case(v) and v[3] == ()
            t = written(v) if type(v) is int else f'{quoted(v[1])}.{v[2]}' if easy else x[1] if x[1] not in self.locals and quoted(x[1]) == x[1] else 'const ' + quoted(x[1])
            if t.startswith('const') and lab: t = f'({t})'
        elif op == 'prim':
            names = ('left', 'right'); a, b = x[2]; sign = {'add': ' + ', 'sub': ' - ', 'mul': '*'}.get(x[1])
            if a == b:
                l = r = ('' if self.sites[a][0] == 'let' else quoted(a) + ':') + self.flat(a, a, 3)   # one site in both places
                t = f'{l}{sign}{r}' if sign else f'{x[1]}({l}, {r})'
            elif sign:
                own = 2 if x[1] == 'mul' else 1
                same_sign = self.sites[a][0] == 'prim' and self.sites[a][1] == x[1] and self.sites[a][2][0] != self.sites[a][2][1] and not self.lab(a, base + '-left')
                product = lambda c: own == 1 and self.sites[c][0] == 'prim' and self.sites[c][1] == 'mul'
                t = mine(a, '-left', own if same_sign else 2 if product(a) else 3) + sign + mine(b, '-right', 2 if product(b) else 3)
            else: t = f'{x[1]}({mine(a, "-left")}, {mine(b, "-right")})'; level = 0
            if sign and level > (2 if x[1] == 'mul' else 1): t = f'({t})'
        elif op == 'tuple': t = '<' + ', '.join(mine(c, f'-{i}') for i, c in enumerate(x[1])) + '>'
        elif op == 'call': t = f'{quoted(x[1])}(' + ', '.join(mine(c, f'-{i}') for i, c in enumerate(x[2])) + ')'
        elif op == 'length': t = f'length({mine(x[1], "-of")})'
        elif op == 'get': t = f'{mine(x[1], "-of", 4)}[{mine(x[2], "-at")}]'
        elif op == 'case': t = f'{quoted(x[1])}.{x[2]}({mine(x[3], "-in")})'
        else:                                     # let, if, case: in parentheses, with semicolons
            t = '(' + '; '.join(y.strip() for y in self.block(s, pos, 0, [0], True)) + ')'
        return f'({lab}{t})' if inside else lab + t
    def style(self, s, pos, count):
        """if, guard or case, and which part goes last: the choice that explains most of the names."""
        _, subject, choice, arms, other = self.sites[s]
        if len(arms) != 1 or other is None: return 'case', None
        used = f'{s}.b0' in self.names; body = arms[0][1]
        compared = choice == 'order' and self.sites[subject][:2] == ['prim', 'compare'] and not used
        size = lambda c: 1 + sum(map(size, kids(self.sites[c])))
        big = lambda c: 1000 * (self.sites[c][0] in ('let', 'case_of')) + size(c)
        best = []
        for style in ('guard', 'if', 'case'):
            for yes in (True, False):
                if not yes and (used or style == 'case'): continue
                here = f'{pos}-if{count + 1}' if style == 'guard' else pos; base = s if not self.plain else here
                then, rest = (body, other) if yes else (other, body)
                hits = (s == here) + (subject == base + '-look')
                steps = {'guard': (base + '-then', pos), 'if': (base + '-then', base + '-else'), 'case': (f'{base}-{arms[0][0]}', base + '-else')}[style]
                hits += (then == steps[0]) + (rest == steps[1] or rest.startswith(pos + '-if') and style == 'guard')
                taste = (style == 'guard' and big(then) < 12 and big(rest) >= 1000) * 2 + (style == 'if') + (yes) * .5 - (style == 'case') + (big(then) <= big(rest)) * .7
                best.append((0 if self.plain else hits, taste, style, yes))
        _, _, style, yes = max(best); return style, yes
    def block(self, s, pos, ind, guards, flat=False):
        """Lines, all beginning in column ind."""
        pad = ' ' * ind; x = self.sites[s]
        if x[0] == 'let':
            name = self.names[s]; first = self.sites[x[1]][0]
            value = self.value_lines(f'{pad}let {name} = ', x[1], s + '-is', ind, flat)
            return value + self.block(x[2], pos, ind, guards, flat)
        if x[0] != 'case_of':
            return self.wide(s, pos, ind, '', flat)
        _, subject, choice, arms, other = x
        style, yes = self.style(s, pos, guards[0])
        if style == 'guard': guards[0] += 1; here = f'{pos}-if{guards[0]}'
        else: here = pos
        lab = self.lab(s, here); base = here if self.plain else s
        if style == 'case':
            shown = self.flat(subject, base + '-look', 1)
            out = [f'{pad}{lab}case {shown}' + ('' if arms else f' of {quoted(choice)}')]
            for i, (k, b) in enumerate(arms):
                v = self.names.get(f'{s}.b{i}'); out += self.arm(f'{pad}  {quoted(choice)}.{k}' + (f'({v})' if v else '') + ' -> ', b, f'{base}-{k}', ind, flat)
            if other is not None: out += self.arm(f'{pad}  else -> ', other, base + '-else', ind, flat)
            return out
        k, body = arms[0]; v = self.names.get(f'{s}.b0'); then, rest = (body, other) if yes else (other, body)
        if choice == 'order' and self.sites[subject][:2] == ['prim', 'compare'] and not v and self.sites[subject][2][0] != self.sites[subject][2][1] and not self.lab(subject, base + '-look'):
            a, b = self.sites[subject][2]; sign = next(t for t, z in TESTS.items() if z == (k, yes)); look = base + '-look'
            ask = f'{self.flat(a, look + "-left", 1)} {sign} {self.flat(b, look + "-right", 1)}'
        else: ask = f'{self.flat(subject, base + "-look", 1)} is {"" if yes else "not "}{quoted(choice)}.{k}' + (f'({v})' if v else '')
        head = f'{pad}{lab}if {ask} then '
        out = self.part(head, then, base + '-then', ind, flat)
        if style == 'guard': return out + self.block(rest, pos, ind, guards, flat)
        if flat: out[-1] += ' else ' + self.part('', rest, base + '-else', 0, True)[0]; return out
        nxt = self.sites[rest]
        if nxt[0] == 'case_of' and (self.plain or rest == base + '-else') and self.style(rest, base + '-else', 0)[0] == 'if':
            more = self.block(rest, base + '-else', ind, [0]); more[0] = f'{pad}else {more[0].strip()}'
            return out + more
        return out + self.part(f'{pad}else ', rest, base + '-else', ind, flat)
    def part(self, head, s, pos, ind, flat):
        if flat: return [head + self.flat(s, pos, 0)]
        one = head + self.flat(s, pos, 0) if self.sites[s][0] not in ('let', 'case_of') else None
        if one and len(one) <= WIDTH: return [one]
        return [head.rstrip(), *self.block(s, pos, ind + 2, [0])]
    arm = lambda self, head, s, pos, ind, flat: self.part(head, s, pos, ind + 2, flat)
    def value_lines(self, head, s, pos, ind, flat):
        return self.part(head, s, pos, ind, flat)
    def wide(self, s, pos, ind, head, flat):
        """An expression that is no let, if or case; broken at its brackets if it is too long."""
        line = ' ' * ind + self.flat(s, pos, 0)
        x = self.sites[s]
        if flat or len(line) <= WIDTH or x[0] not in ('tuple', 'call'): return [line]
        base = pos if self.plain else s; kids_ = x[1] if x[0] == 'tuple' else x[2]
        if not kids_: return [line]
        out = [' ' * ind + self.lab(s, pos) + ('<' if x[0] == 'tuple' else quoted(x[1]) + '(')]
        for i, c in enumerate(kids_):
            rows = self.block(c, f'{base}-{i}', ind + 2, [0]); out += rows; out[-1] += ',' if i < len(kids_) - 1 else '>' if x[0] == 'tuple' else ')'
        return out

def leaves(p): return [p[1]] if p[0] == 'var' else [x for q in p[3] for x in leaves(q)]
def pattern(p): return quoted(p[1]) if p[0] == 'var' else f'{quoted(p[1])}.{p[2]}' + (f'({pattern(p[3][0])})' if p[3] else '')
def kids(x):
    return {'prim': lambda: x[2], 'tuple': lambda: x[1], 'call': lambda: x[2], 'length': lambda: x[1:], 'get': lambda: x[1:], 'let': lambda: x[1:],
            'case': lambda: x[3:], 'case_of': lambda: [x[1], *(b for _, b in x[3]), *([x[4]] if x[4] is not None else [])]}.get(x[0], lambda: [])()
def differ(a, b, path=''):
    if type(a) is type(b) is dict:
        for k in a:
            if k not in b: return f'{path}/{k}'
            if raw(a[k]) != raw(b[k]): return differ(a[k], b[k], f'{path}/{k}')
    return path or 'the order of its members'
def write(doc, plain=False):
    try: return Writer(doc, plain).text()
    except (KeyError, TypeError, IndexError, StopIteration, AttributeError) as e: raise Refused(f'this is no complete Loom document ({type(e).__name__} {e})')

# -------------------------------------------------------------- the price beside the line
def bits(n): return max(1, n.bit_length())
def quote(op, a, b, zero=False):
    """[work, most construction] for operands of a and b digits, by the tables E3-b and E4-b."""
    m, p = max(a, b), bits(2 * (a + b + 2)); K = max(1, a - b + 1)
    if op == 'add': return a + b + 3 * (m + 1) + 4 * p, m + 1
    if op == 'sub': return 2 * a + b + 2 * (m + 1) + 4 * p, a
    if op == 'compare': return a + b + 4 + 4 * p + 2 * m * (a == b), 2
    if op == 'mul': R = a + b; return a + b + R + R + 8 * p + a * b + 2 * R, R
    if op == 'divmod':
        if zero: return a + b + 4, 3
        R = a + 4
        if a < b: return a + b + R + 8 * p + R, R
        B = b + 1; return a + b + R + B + K + 8 * p + B + K * (B + 1) + b + R, R
    if op == 'shl': u = 2 ** b - 1; R = a + u; return a + b + R + 4 * bits(2 * (R + 2)) + b + R, R
    if op == 'shr':
        l = 0 if b == 1 else 2 ** (b - 1); p = bits(2 * (a + 2)); R = max(1, a - l) if b <= bits(a) else 1
        return a + b + R + 4 * p + (b + R if b <= bits(a) else 1), R
    R = min(a, b) if op == 'and' else m
    return a + b + R + 4 * p + R + 1, R
def price(prog, digits):
    rows = {}; seen = {}
    def width(f, s):
        x = prog.doc['program']['definitions'][f]['sites'][s]; op = x[0]; w = c = 0; out = digits
        kids_w = [width(f, k) for k in kids(x)]
        if op == 'local': w = 1
        elif op == 'literal': v = prog.doc['pool'][x[1]]; w = 1; out = bits(v) if type(v) is int else v[1] if v[0] == 'natural' else 1
        elif op == 'prim': d = prog.sites[f, x[2][1]]; w, c = quote(x[1], *kids_w, d.op == 'value' and d.value == 0); out = 1 if x[1] in ('compare', 'divmod') else c
        elif op == 'call': w = 1
        elif op == 'tuple': w, c = sum(kids_w) + len(kids_w) + 1, len(kids_w) + 1; out = 1
        elif op == 'case': w, c = kids_w[0] + 2, 2; out = 1
        elif op == 'length': w, c = 1 + digits, digits
        elif op == 'get': w = 2 + kids_w[1]
        elif op == 'let': out = kids_w[1]
        elif op == 'case_of': out = max(kids_w[1:])
        r = rows.setdefault(prog.lines[f, s], [0, 0]); r[0] += w; r[1] += c
        return out
    for f, d in prog.doc['program']['definitions'].items():
        for top in [d['root']] if 'root' in d else [r['body'] for r in d['rules']]: width(f, top)
    line = prog.defs[prog.entry]['line']; rows.setdefault(line, [0, 0])[0] += 1
    return rows
def paid(prog, record):
    rows = {}
    for row in open(record, encoding='utf-8'):
        r = json.loads(row)
        if r.get('kind') != 'private-event': continue
        f, _, s = r['site'].partition('.'); line = prog.defs[f]['line'] if s == 'entry' else prog.lines[f, s]
        x = rows.setdefault(line, [0, 0, 0]); x[0] += r['event_debit'][0]; x[1] += r['event_debit'][1]; x[2] += 1
    return rows
def beside(text, rows, heads, last):
    out = [''.join(f'{h:>9}' for h in heads) + '  |']
    for n, line in enumerate(text.rstrip('\n').split('\n'), 1):
        out.append(''.join(f'{x:>9}' for x in rows.get(n, [''] * len(heads))) + f'  | {line}')
    return '\n'.join([*out, ''.join(f'{sum(r[i] for r in rows.values()):>9}' for i in range(len(heads))) + '  | ' + last])

def load(path):
    def once(pairs):
        d = dict(pairs)
        if len(d) < len(pairs): raise Refused('a member stands twice in the document')
        return d
    with open(path, 'rb') as f: return json.loads(f.read().decode('utf-8'), object_pairs_hook=once)
def main(a):
    if len(a) < 2 or a[0] not in ('doc', 'text', 'price', 'paid', 'sites'): print(__doc__.strip()); return 2
    try:
        if a[0] == 'text': print(write(load(a[1]), '--plain' in a), end=''); return 0
        with open(a[1], 'rb') as f: text = f.read().decode('utf-8')
        prog = Program(text)
        if a[0] == 'doc': print(raw(prog.doc))
        if a[0] == 'price': print(beside(text, price(prog, int(a[a.index('--digits') + 1]) if '--digits' in a else 8), ['work', 'constr.'], 'every line run through once'))
        if a[0] == 'paid': print(beside(text, paid(prog, a[2]), ['work', 'constr.', 'steps'], 'the whole run'))
        if a[0] == 'sites':
            for (f, s), n in prog.lines.items(): print(f'{n:>5}  {f}.{s}')
    except Refused as e: print(f'refused: {e}', file=sys.stderr); return 2
    except (OSError, UnicodeError, ValueError) as e: print(f'refused: {a[1]} cannot be read: {e}', file=sys.stderr); return 2
    except RecursionError: print('refused: too many brackets or lines inside each other', file=sys.stderr); return 2
    return 0
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
