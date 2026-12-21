#!/usr/bin/env python3
"""Replay the finite Loom word/role census without importing repository code.

All source forms and fault variants are data. No Loom definitions are executed.
Integer columns and offsets below are raw ASCII byte positions for this panel.
"""
from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json
import re

PIN = '554bea9417426cbcedfb2d0117e2b274058d5a66'
SPELLINGS = (
    'def', 'add', 'sub', 'mul', 'tuple', 'row', 'Def', 'ADD', 'tuple0', '_x',
    'x', 'f', 'main', 'missing', 'none', 'a9',
)
CONTEXTS = (
    'append_global', 'main_binder', 'bare', 'call0', 'call1', 'call2', 'call3',
    'entry', 'late_binder', 'nested_bare', 'nested_call1',
)
MUTANTS = (
    'fold_case', 'reserved_prefix', 'row_constructor', 'global_as_local',
    'call_local', 'tuple_arity_one', 'entry_as_parameter',
)
WORD = r'[A-Za-z_][A-Za-z_0-9]*'
MAX_DEFS, MAX_NODES, MAX_SOURCE = 4, 32, 4096


def case(context, word):
    first, second, third, entry = 'def main[x]=x', 'def f[y]=y', None, 'main'
    if context == 'append_global':
        third = f'def {word}[z]=z'
    elif context == 'main_binder':
        first = f'def main[{word}]={word}'
    elif context == 'late_binder':
        third = f'def late[{word}]=0'
    elif context == 'entry':
        entry = word
    else:
        args = {'call0': '[]', 'call1': '[x]', 'call2': '[x,0]', 'call3': '[x,0,1]',
                'nested_call1': '[x]'}
        focus = word + args.get(context, '')
        if context.startswith('nested_'):
            focus = 'tuple[0,' + focus + ']'
        first = 'def main[x]=' + focus
    return {'id': f'{context}:{word}', 'spelling': word, 'context': context,
            'entry': entry, 'source': ''.join(line + '\n' for line in (first, second, third) if line is not None)}


@dataclass(frozen=True)
class Token:
    kind: str
    raw: str
    start: int
    end: int
    line: int
    column: int


@dataclass(frozen=True)
class Node:
    form: str
    word: Token
    end: int
    children: tuple = ()


@dataclass(frozen=True)
class Definition:
    name: Token
    parameters: tuple
    body: Node
    start: int


def letters(c):
    return 'a' <= c <= 'z' or 'A' <= c <= 'Z' or c == '_'


def digit(c):
    return '0' <= c <= '9'


def invocation_word(s):
    return bool(s) and letters(s[0]) and all(letters(c) or digit(c) for c in s)


def lex(text):
    """Reader-like maximal scanner. Only the stipulated ASCII domain."""
    assert len(text) <= MAX_SOURCE and text.isascii(), 'CAPPED or non-ASCII'
    i, line, column, length = 0, 1, 1, len(text)
    while i < length:
        c = text[i]
        if c in '\r\n':
            i += 2 if text[i:i+2] == '\r\n' else 1
            line += 1
            column = 1
            continue
        if c in ' \t':
            i, column = i + 1, column + 1
            continue
        start = i
        i += 1
        if letters(c):
            kind = 'word'
            while i < length and (letters(text[i]) or digit(text[i])):
                i += 1
        elif digit(c):
            kind = 'digits'
            while i < length and digit(text[i]):
                i += 1
            assert c != '0' or i == start + 1, ('read.noncanonical_natural', start)
        else:
            assert c in '[],=', ('read.character', start)
            kind = c
        yield Token(kind, text[start:i], start, i, line, column)
        column += i - start
    yield Token('eof', '', i, i, line, column)


class Reader:
    def __init__(self, source):
        self.ts = tuple(lex(source))
        self.cursor = 0
        self.nodes = 0

    def peek(self):
        return self.ts[self.cursor]

    def take(self, kind, raw=None):
        t = self.peek()
        assert t.kind == kind and (raw is None or t.raw == raw), ('read.syntax', kind, raw, t.start)
        self.cursor += 1
        return t

    def comma_list(self, fn):
        out = []
        self.take('[')
        if self.peek().kind != ']':
            out.append(fn())
            while self.peek().kind == ',':
                self.take(',')
                out.append(fn())
        return tuple(out), self.take(']')

    def expression(self):
        self.nodes += 1
        assert self.nodes <= MAX_NODES, 'CAPPED expression nodes'
        if self.peek().kind == 'digits':
            t = self.take('digits')
            return Node('Literal', t, t.end)
        t = self.take('word')
        if self.peek().kind != '[':
            return Node('Reference', t, t.end)
        cs, close = self.comma_list(self.expression)
        return Node('Apply', t, close.end, cs)

    def definitions(self):
        ds = []
        while self.peek().kind != 'eof':
            assert len(ds) < MAX_DEFS, 'CAPPED definitions'
            start = self.take('word', 'def').start
            name = self.take('word')
            ps, _ = self.comma_list(lambda: self.take('word'))
            self.take('=')
            ds.append(Definition(name, ps, self.expression(), start))
        return ds


def read_form(n):
    form = [n.form, n.word.raw, n.word.start, n.end]
    return form + [[read_form(c) for c in n.children]] if n.form == 'Apply' else form


def pack_reader(reader, defs):
    return {
        'word_tokens': [[t.raw, t.start, t.end] for t in reader.ts if t.kind == 'word'],
        'eof': [reader.ts[-1].start, reader.ts[-1].line, reader.ts[-1].column],
        'definitions': [
            {'name': [d.name.raw, d.name.start, d.name.end],
             'parameters': [[p.raw, p.start, p.end] for p in d.parameters],
             'span': [d.start, d.body.end], 'body': read_form(d.body)}
            for d in defs
        ],
    }


class Refusal(Exception):
    def __init__(self, pass_name, code, facts, at):
        self.info = {'pass': pass_name, 'cause': code, 'facts': facts, 'at': at}


def location(t, index, path=None):
    if t is None:
        return {'kind': 'entry_argument', 'definition_index': None, 'expr_path': None,
                'source_offset': None, 'line': None, 'column': None}
    return {'kind': 'in_definition', 'definition_index': index, 'expr_path': path,
            'source_offset': t.start, 'line': t.line, 'column': t.column}


class Resolver:
    """Pass-ordered, text-derived source model. Not the matrix oracle."""
    def __init__(self, mutant=None):
        self.mutant = mutant
        self.globals, self.locals = {}, None

    def normalized(self, x):
        return x.lower() if self.mutant == 'fold_case' else x

    def reserved(self, s):
        s = self.normalized(s)
        for word, role in [('def', 'keyword'), ('add', 'primitive'), ('sub', 'primitive'),
                           ('mul', 'primitive'), ('tuple', 'constructor')]:
            if s == word or self.mutant == 'reserved_prefix' and s.startswith(word):
                return role, word
        if self.mutant == 'row_constructor' and s == 'row':
            return 'constructor', 'tuple'
        return None

    @staticmethod
    def reject(phase, token, index, path, code, **facts):
        raise Refusal(phase, code, {k: str(v) for k, v in facts.items()}, location(token, index, path))

    def lookup(self, parameter, raw):
        key = self.normalized(raw)
        if key == self.normalized(parameter):
            return 'local', None
        reservation = self.reserved(raw)
        if reservation is not None:
            return reservation
        if key in self.globals:
            return 'definition', self.globals[key]
        return 'absent', None

    def solve(self, defs, entry):
        self.globals, self.locals = {}, None
        try:
            for index, d in enumerate(defs):
                name, key = d.name.raw, self.normalized(d.name.raw)
                if self.reserved(name):
                    self.reject('globals', d.name, index, None, 'check.reserved_global',
                                name=name, declaration_index=index)
                if key in self.globals:
                    self.reject('globals', d.name, index, None, 'check.duplicate_global',
                                name=name, first_index=self.globals[key], second_index=index)
                self.globals[key] = index
            for index, d in enumerate(defs):
                if len(d.parameters) != 1:
                    self.reject('arity', d.name, index, None, 'check.unsupported_definition_arity',
                                name=d.name.raw, actual=len(d.parameters))
            self.locals = []
            for index, d in enumerate(defs):
                p = d.parameters[0]
                key = self.normalized(p.raw)
                if self.reserved(p.raw):
                    self.reject('binders', p, index, None, 'check.reserved_binder',
                                name=p.raw, definition_index=index)
                if key in self.globals:
                    self.reject('binders', p, index, None, 'check.binder_global_collision',
                                name=p.raw, definition_index=index, global_index=self.globals[key])
                self.locals.append([p.raw, 0])
            bodies = [self.resolve(i, d.parameters[0].raw, d.body, []) for i, d in enumerate(defs)]
            reservation = self.reserved(entry)
            if reservation:
                self.reject('entry', None, None, None, 'invoke.entry_wrong_role',
                            name=entry, actual_role=reservation[0])
            selected = self.globals.get(self.normalized(entry))
            if selected is None and self.mutant == 'entry_as_parameter':
                selected = next((i for i, (p, _) in enumerate(self.locals) if p == entry), None)
            if selected is None:
                self.reject('entry', None, None, None, 'invoke.entry_missing', name=entry)
            verdict = {'status': 'admitted', 'entry_index': selected, 'bodies': bodies}
        except Refusal as error:
            verdict = {'status': 'refused', **error.info}
        return dict(verdict, globals=self.globals, locals=self.locals)

    def resolve(self, index, param, node, path):
        word, name = node.word, node.word.raw
        if node.form == 'Literal':
            return ['Literal', name]
        role, target = self.lookup(param, name)
        def fail(code, **facts):
            self.reject('body', word, index, path, code, name=name, **facts)
        if node.form == 'Reference':
            if role == 'local' or self.mutant == 'global_as_local' and role == 'definition':
                return ['Local_slot', 0]
            if role == 'absent':
                fail('resolve.unbound_variable')
            fail('resolve.wrong_role', actual_role=role, required_role='local')
        arity = len(node.children)
        if role == 'absent':
            fail('resolve.unknown_call')
        if role == 'local' and self.mutant == 'call_local' and arity == 1:
            role, target = 'definition', index
        if role in ('keyword', 'local'):
            fail('resolve.wrong_role', actual_role=role, required_role='callable')
        if role == 'primitive' and arity != 2:
            fail('resolve.primitive_arity', expected=2, actual=arity)
        if role == 'definition' and arity != 1:
            fail('resolve.named_arity', expected=1, actual=arity)
        if role == 'constructor' and self.mutant == 'tuple_arity_one' and arity != 1:
            fail('resolve.primitive_arity', expected=1, actual=arity)
        children = [self.resolve(index, param, c, path + [i]) for i, c in enumerate(node.children)]
        if role == 'constructor':
            return ['Tuple', children]
        if role == 'definition':
            return ['Call', target, children]
        assert role == 'primitive'
        return ['Arithmetic', target.capitalize(), children]


# Declarative matrix, independently written from CHECKER.md. It does not parse,
# visit a resolved expression or invoke Resolver.lookup/Resolver.reserved.
# Columns are in CONTEXTS order. The entry/check anchor is part of each oracle cell.
CLASSES = {
    'keyword': ('def',),
    'primitive': ('add', 'sub', 'mul'),
    'constructor': ('tuple',),
    'definition': ('f', 'main'),
    'local': ('x',),
    'ordinary': ('row', 'Def', 'ADD', 'tuple0', '_x', 'missing', 'none', 'a9'),
}
CLASS_OF = {name: role for role, names in CLASSES.items() for name in names}
MATRIX = {
    'keyword':     'RG RB WR WC WC WC WC ER RB WR WC',
    'primitive':   'RG RB WR PA PA OP PA ER RB WR PA',
    'constructor': 'RG RB WR TU TU TU TU ER RB WR TU',
    'definition':  'DG BG WR NA NC NA NA OK BG WR NC',
    'local':       'LG OK LO WC WC WC WC EM OK LO WC',
    'ordinary':    'OK OK UV UC UC UC UC EM OK UV UC',
}
LOCAL = ['Local_slot', 0]
ZERO = ['Literal', '0']
ONE = ['Literal', '1']


def source_oracle(context, w, source):
    """Template layout, not a parse of the subject scanner's tokens."""
    main_parameter = w if context == 'main_binder' else 'x'
    names_params = [('main', main_parameter), ('f', 'y')]
    if context == 'append_global':
        names_params.append((w, 'z'))
    elif context == 'late_binder':
        names_params.append(('late', w))
    def atom(form, raw, start):
        return [form, raw, start, start + len(raw)]
    def call(head, start, items):
        p = start + len(head) + 1
        args = []
        for form, raw in items:
            a = atom(form, raw, p)
            args.append(a)
            p = a[3] + 1
        return ['Apply', head, start, p + int(not args), args]
    ds = []
    s = 0
    for ix, (n, p) in enumerate(names_params):
        ns, ps = s + 4, s + 5 + len(n)
        start = ps + len(p) + 2
        b = atom('Reference', p, start)
        if ix == 2 and context == 'late_binder':
            b = atom('Literal', '0', start)
        if ix == 0 and context == 'bare':
            b = atom('Reference', w, start)
        if ix == 0 and context.startswith('call'):
            items = [('Reference', 'x'), ('Literal', '0'), ('Literal', '1')]
            b = call(w, start, items[:int(context[-1])])
        if ix == 0 and context.startswith('nested_'):
            inner = (atom('Reference', w, start + 8) if context == 'nested_bare' else
                     call(w, start + 8, [('Reference', 'x')]))
            b = ['Apply', 'tuple', start, inner[3] + 1, [atom('Literal', '0', start + 6), inner]]
        ds.append({'name': [n, ns, ns + len(n)], 'parameters': [[p, ps, ps + len(p)]],
                   'span': [s, b[3]], 'body': b})
        s = b[3] + 1
    return {
        'word_tokens': [[m.group(), m.start(), m.end()] for m in re.finditer(WORD, source)],
        'eof': [s, len(ds) + 1, 1],
        'definitions': ds,
    }


def expected(case_row, raw):
    c, name, source = (case_row[k] for k in ('context', 'spelling', 'source'))
    role = CLASS_OF[name]
    mark = MATRIX[role].split()[CONTEXTS.index(c)]
    ds = raw['definitions']
    globals_ = {}
    for i, d in enumerate(ds):
        if i == 2 and mark in ('RG', 'DG'):
            break
        globals_[d['name'][0]] = i
    locals_ = None if mark in ('RG', 'DG') else []
    if locals_ is not None:
        for i, d in enumerate(ds):
            if mark in ('LG', 'RB', 'BG') and i == (2 if c == 'late_binder' else 0):
                break
            locals_.append([d['parameters'][0][0], 0])
    context = {'globals': globals_, 'locals': locals_}

    def refused(phase, code, idx=None, path=None, offset=None, **facts):
        if offset is None:
            at = {'kind': 'entry_argument', 'definition_index': None, 'expr_path': None,
                  'source_offset': None, 'line': None, 'column': None}
        else:
            prefix = source[:offset]
            at = {'kind': 'in_definition', 'definition_index': idx, 'expr_path': path,
                  'source_offset': offset, 'line': prefix.count('\n') + 1,
                  'column': len(prefix.rsplit('\n', 1)[-1]) + 1}
        return {'status': 'refused', 'pass': phase, 'cause': code,
                'facts': {'name': name, **{k: str(v) for k, v in facts.items()}},
                'at': at, **context}

    if mark == 'RG':
        return refused('globals', 'check.reserved_global', 2, offset=ds[2]['name'][1], declaration_index=2)
    if mark == 'DG':
        return refused('globals', 'check.duplicate_global', 2, offset=ds[2]['name'][1],
                       first_index={'main': 0, 'f': 1}[name], second_index=2)
    if mark in ('RB', 'BG', 'LG'):
        i = 2 if c == 'late_binder' else 0
        offset = ds[i]['parameters'][0][1]
        if mark == 'RB':
            return refused('binders', 'check.reserved_binder', i, offset=offset, definition_index=i)
        return refused('binders', 'check.binder_global_collision', i, offset=offset,
                       definition_index=i, global_index={'main': 0, 'f': 1, 'x': 2}[name])
    if mark == 'ER':
        return refused('entry', 'invoke.entry_wrong_role', actual_role=role)
    if mark == 'EM':
        return refused('entry', 'invoke.entry_missing')
    nested = c.startswith('nested')
    node = ds[0]['body'][4][1] if nested else ds[0]['body']
    path, off = ([1] if nested else []), node[2]
    body_args = {0: [], 1: [LOCAL], 2: [LOCAL, ZERO], 3: [LOCAL, ZERO, ONE]}
    arc = {'call0': 0, 'call1': 1, 'call2': 2, 'call3': 3, 'nested_call1': 1}
    if mark in ('WR', 'WC'):
        return refused('body', 'resolve.wrong_role', 0, path, off,
                       actual_role=role, required_role='local' if mark == 'WR' else 'callable')
    if mark in ('PA', 'NA'):
        return refused('body', 'resolve.primitive_arity' if mark == 'PA' else 'resolve.named_arity',
                       0, path, off, expected=2 if mark == 'PA' else 1, actual=arc[c])
    if mark in ('UV', 'UC'):
        return refused('body', 'resolve.unbound_variable' if mark == 'UV' else 'resolve.unknown_call', 0, path, off)
    by_kind = {
        'OK': lambda: LOCAL, 'LO': lambda: LOCAL,
        'OP': lambda: ['Arithmetic', {'add': 'Add', 'sub': 'Sub', 'mul': 'Mul'}[name], body_args[arc[c]]],
        'NC': lambda: ['Call', {'main': 0, 'f': 1}[name], body_args[arc[c]]],
        'TU': lambda: ['Tuple', body_args[arc[c]]],
    }
    v = by_kind[mark]()
    bodies = [['Tuple', [ZERO, v]] if nested else v, LOCAL]
    if c == 'append_global':
        bodies.append(LOCAL)
    if c == 'late_binder':
        bodies.append(ZERO)
    return {'status': 'admitted', 'entry_index': int(c == 'entry' and name == 'f'), 'bodies': bodies, **context}


def expected_text(res, defs):
    def show(x):
        if x[0] == 'Literal':
            return 'n' + x[1]
        if x[0] == 'Local_slot':
            return '$' + str(x[1])
        if x[0] == 'Tuple':
            return 'tuple[' + ','.join(map(show, x[1])) + ']'
        return (x[1].lower() if x[0] == 'Arithmetic' else 'call#' + str(x[1])) + '(' + ','.join(map(show, x[2])) + ')'
    if res['status'] == 'admitted':
        return '|'.join([f'ok|entry={res["entry_index"]}'] + [
            f'{i}:{d.name.raw}[{d.parameters[0].raw}]={show(body)}'
            for i, (d, body) in enumerate(zip(defs, res['bodies']))
        ])
    at = res['at']
    if at['kind'] == 'entry_argument':
        loc = 'entry'
    else:
        i, p, off, ln, col = (at[k] for k in ('definition_index', 'expr_path', 'source_offset', 'line', 'column'))
        path = '-' if p is None else json.dumps(p, separators=(',', ':'))
        loc = f'{i}:{path}@{off}/{ln}/{col}'
    return '|'.join([res['cause'], f'at={loc}'] + [f'{k}={v}' for k, v in res['facts'].items()])


def occurrences(defs, entry):
    out = []
    for index, d in enumerate(defs):
        out.append(('global', d.name.raw, index, None, d.name.start, None, None))
        for p in d.parameters:
            out.append(('binder', p.raw, index, None, p.start, None, None))
        def visit(node, path):
            if node.form != 'Literal':
                out.append(('call' if node.form == 'Apply' else 'reference', node.word.raw,
                            index, path, node.word.start,
                            len(node.children) if node.form == 'Apply' else None, node))
            for j, child in enumerate(node.children):
                visit(child, path + (j,))
        visit(d.body, ())
    out.append(('entry', entry, None, None, None, None, None))
    return out


def occurrence_key(o, defs, res, *, focal=False):
    kind, name, i, path, off, arity, node = o
    footprint = ()
    if res['status'] == 'refused':
        at = res['at']
        if i != at['definition_index'] or off != at['source_offset']:
            return (kind, name, path, arity, 'other_refusal', ()) if focal else None
        effect = res['cause']
        f = res['facts']
        footprint = tuple((k, f[k]) for k in ('actual_role', 'required_role', 'expected', 'actual') if k in f)
        if 'first_index' in f:
            footprint += (('global_relation', 'past'),)
        if 'global_index' in f:
            gi = int(f['global_index'])
            footprint += (('global_relation', 'past' if gi < i else 'same' if gi == i else 'future'),)
    else:
        effect = 'admitted'
        if kind in ('reference', 'call'):
            projected = res['bodies'][i]
            for j in path:
                projected = projected[1 if projected[0] == 'Tuple' else 2][j]
            target_op = projected[0]
            footprint = (('operator', target_op),)
            if target_op == 'Arithmetic':
                footprint += (('primitive', projected[1]),)
            if target_op == 'Call':
                j = projected[1]
                footprint += (('target', 'self' if i == j else 'forward' if i < j else 'back'),)
        if kind == 'binder':
            footprint = (('declaration_position', 'first' if i == 0 else 'later'),)
    return (kind, name, path, arity, effect, footprint)


def focus_occ(c, obs):
    context, word = c['context'], c['spelling']
    kind, idx, path = {
        'append_global': ('global', 2, None), 'main_binder': ('binder', 0, None),
        'late_binder': ('binder', 2, None), 'entry': ('entry', None, None),
        'bare': ('reference', 0, ()), 'nested_bare': ('reference', 0, (1,)),
        'nested_call1': ('call', 0, (1,)),
    }.get(context, ('call', 0, ()))
    hits = [o for o in obs if o[:4] == (kind, word, idx, path)]
    assert len(hits) == 1, (c['id'], hits)
    return hits[0]


def fixture_index(data):
    inline, opaque, found = [], [], []
    for ln, text in enumerate(data.splitlines(), 1):
        f = json.loads(text)
        if 'source' not in f:
            opaque.append({'line': ln, 'id': f['id'], 'descriptor': f, 'status': 'NOT RUN (opaque deep descriptor, outside bound)'})
            continue
        r = Reader(f['source'])
        defs = r.definitions()
        assert invocation_word(f['entry'])
        res = Resolver().solve(defs, f['entry'])
        assert expected_text(res, defs) == f['expect'], (ln, f['expect'], expected_text(res, defs))
        ident = {'line': ln, 'id': f['id']}
        inline.append(dict(ident, comparison='expectation text identical'))
        os = occurrences(defs, f['entry'])
        for o in os:
            k = occurrence_key(o, defs, res)
            if k is not None:
                where = {'definition_index': o[2], 'expr_path': o[3], 'source_offset': o[4]}
                found.append((k, dict(ident, anchor=where), f['source'], f['entry']))
        # A collected global which preempts itself through another binder.
        if res.get('cause') == 'check.binder_global_collision':
            global_idx = int(res['facts']['global_index'])
            o = next(o for o in os if o[0] == 'global' and o[2] == global_idx)
            relative = 'blocks_past_binder' if global_idx > res['at']['definition_index'] else 'blocks_same_or_later_binder'
            found.append(((o[0], o[1], None, None, 'other_refusal', (('effect', relative),)),
                          dict(ident, anchor={'definition_index': o[2], 'expr_path': None, 'source_offset': o[4]}),
                          f['source'], f['entry']))
    return inline, opaque, found


def join_focus(c, defs, result, fixture_occurrences):
    focal = focus_occ(c, occurrences(defs, c['entry']))
    k = occurrence_key(focal, defs, result, focal=True)
    if c['id'] == 'append_global:x':
        assert k[4] == 'other_refusal' and result['cause'] == 'check.binder_global_collision'
        k = k[:5] + ((('effect', 'blocks_past_binder'),),)
    kind, word, path, arity, effect, footprint = k
    exact, analogues, same = [], [], []
    for other, desc, s, e in fixture_occurrences:
        if s == c['source'] and e == c['entry'] and other == k:
            same.append(desc)
        if other == k:
            exact.append(desc)
        elif other[0] == kind and other[4] == effect and other[5] == footprint:
            # Same effect and role signature. Spelling/path/arity differences are visible.
            rank = (other[1] != word, other[2] != path, other[3] != arity, desc['line'])
            analogues.append((rank, dict(desc, actual_spelling=other[1], actual_arity=other[3])))
    analogues.sort(key=lambda x: x[0])
    # Keep counts and a few actual anchored examples, not all boilerplate analogues.
    return {'focus': {'kind': kind, 'name': word, 'source_offset': focal[4], 'path': path, 'arity': arity,
                      'disposition': effect, 'signature': footprint},
            'coverage': 'exact_role' if exact else 'analogue_only' if analogues else 'gap',
            'exact_role': exact, 'same_source_entry': same,
            'analogue_count': len(analogues), 'analogue_examples': [alt for _, alt in analogues[:2]]}


def nesting(rows):
    pairs = []
    for w in SPELLINGS:
        for root, wrap in [('bare', 'nested_bare'), ('call1', 'nested_call1')]:
            a, b = (rows[f'{c}:{w}']['outcome'] for c in (root, wrap))
            assert a['status'] == b['status'], (w, root)
            if a['status'] == 'refused':
                assert a['cause'] == b['cause'] and a['facts'] == b['facts']
                fr, to = a['at'], b['at']
                assert fr['expr_path'] == [] and to['expr_path'] == [1]
                assert to['source_offset'] == fr['source_offset'] + 8
                assert to['definition_index'] == fr['definition_index'] == 0
                pairs.append([w, root, a['cause'], fr['expr_path'], to['expr_path'],
                              fr['source_offset'], to['source_offset']])
            else:
                assert a['entry_index'] == b['entry_index'] == 0
                assert b['bodies'][0] == ['Tuple', [ZERO, a['bodies'][0]]] and b['bodies'][1:] == a['bodies'][1:]
                pairs.append([w, root, 'admitted', a['bodies'][0], b['bodies'][0]])
    return pairs


def bounded_panel(public):
    manifests = json.loads(Path(__file__).with_name('INPUT_BINDINGS.json').read_text(encoding='utf-8'))
    assert manifests['commit'] == PIN
    assert len(manifests['files']) == 7
    material = {}
    for f in manifests['files']:
        path = f['path']
        p = public / path
        assert p.stat().st_size <= 1048576
        b = p.read_bytes()
        assert sha256(b).hexdigest() == f['sha256'], ('input mismatch', path)
        material[path] = b
    inline, opaque, index = fixture_index(material['compiler/fixtures/checker/cases.jsonl'].decode('utf-8'))
    rows, panels = {}, {}
    shape, refusal, coverage = Counter(), Counter(), Counter()
    max_definitions, max_nodes = 0, 0
    mutants = {m: [] for m in MUTANTS}
    for c in CONTEXTS:
        for w in SPELLINGS:
            f = case(c, w)
            oracle = source_oracle(c, w, f['source'])
            r = Reader(f['source'])
            ds = r.definitions()
            raw = pack_reader(r, ds)
            assert raw == oracle, ('raw reader vs template', f['id'], oracle, raw)
            assert invocation_word(f['entry']) == bool(re.fullmatch(WORD, f['entry'])) == True
            max_definitions = max(max_definitions, len(ds))
            max_nodes = max(max_nodes, r.nodes)
            e = expected(f, oracle)
            actual = Resolver().solve(ds, f['entry'])
            assert e == actual, ('matrix vs separate pass-ordered resolver', f['id'], e, actual)
            cov = join_focus(f, ds, actual, index)
            panels[f['id']] = f
            rows[f['id']] = {'id': f['id'], 'entry': f['entry'], 'invocation_word_valid': True,
                             'raw': raw, 'outcome': actual, 'fixture_join': cov,
                             'agreement': 'exact reader layout and checker projection'}
            if actual['status'] == 'refused':
                # Driver.checker_error projects the structured Checker.location.
                # Internal location components, not a claim about rendered bytes.
                at = actual['at']
                rows[f['id']]['driver_at_projection'] = {
                    k: at[k] for k in ('definition_index', 'expr_path', 'source_offset')
                }
            coverage[cov['coverage']] += 1
            if actual['status'] == 'admitted':
                shape[c] += 1
            else:
                refusal[actual['cause']] += 1
            for m in MUTANTS:
                mutated = Resolver(m).solve(ds, f['entry'])
                a = {k: v for k, v in actual.items() if k not in ('globals', 'locals')}
                b = {k: v for k, v in mutated.items() if k not in ('globals', 'locals')}
                if a != b:
                    mutants[m].append((f['id'], a, b))
    assert len(rows) == 176 and sum(shape.values()) + sum(refusal.values()) == 176
    assert [shape[c] for c in CONTEXTS] == [8,9,1,1,3,4,1,2,9,1,3]
    assert all(mutants[m] for m in MUTANTS)
    joins = {
        'coverage': dict(coverage),
        'complete_source_entry_matches': sum(bool(x['fixture_join']['same_source_entry']) for x in rows.values()),
        'inline': inline, 'opaque': opaque,
    }
    data = {'schema': 'loom-desk-role-matrix/1', 'exact_pin': PIN, 'spellings': SPELLINGS,
            'context_order': CONTEXTS, 'projection': {
                'raw': 'word tokens [spelling, start, end]; spans half-open. Raw body [form, spelling, start, end, optional ordered children]. EOF [offset, line, column].',
                'resolved': 'body forms preserve order; arithmetic and call children are the third element. Literal digits are source strings. globals is the prefix inserted before refusal; locals is null before its pass or the established per-definition slot rows. Refusal facts numeric values are decimal strings.',
                'fixture_join': 'exact_role requires same observed spelling, role occurrence kind, expression path, application arity, result class and semantic signature; not complete identical source/entry. Analogue shares kind/result/signature but differs in spelling, path or arity; shows up to two examples. Unreached unrelated occurrences in refused fixtures do not earn coverage.',
            },
            'counts': {'labelled_cells': len(rows), 'admissions_by_context': dict(shape),
                       'refusals_by_cause': dict(refusal), 'max_definitions': max_definitions,
                       'max_expression_nodes': max_nodes},
            'cells': list(rows.values()), 'nesting': nesting(rows), 'fixtures': joins,
            'mutations': {m: {'changed_cells': [case for case, _, _ in diffs],
                             'count': len(diffs), 'first_projection_difference': diffs[0]}
                          for m, diffs in mutants.items()}}
    return panels, data


def main():
    if not __debug__:
        raise RuntimeError('Assertions are required for this checker; do not use -O.')
    p = ArgumentParser(description=__doc__)
    p.add_argument('--public-root', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--verify', action='store_true', help='read and compare outputs, do not rewrite them')
    a = p.parse_args()
    panels, roles = bounded_panel(a.public_root)
    files = {
        'FIXTURES.jsonl': b''.join((json.dumps(x, separators=(',', ':')) + '\n').encode('utf-8') for x in panels.values()),
        'ROLES.json': (json.dumps(roles, separators=(',', ':')) + '\n').encode('utf-8'),
    }
    for filename, data in files.items():
        dst = a.output / filename
        if a.verify:
            assert dst.read_bytes() == data, ('delivered bytes differ', filename)
        else:
            dst.write_bytes(data)
        print(f'{filename}: {len(data)} bytes sha256 {sha256(data).hexdigest()}')
    print(json.dumps(roles['counts'], sort_keys=True))
    print('nesting checks:', len(roles['nesting']))
    joins = roles['fixtures']
    print('checker descriptors: inline matches', len(joins['inline']), 'opaque', len(joins['opaque']))
    print('fixture join:', json.dumps({**joins['coverage'], 'complete_source_entry_matches': joins['complete_source_entry_matches']}, sort_keys=True))
    print('model mutations:', json.dumps({k: v['count'] for k, v in roles['mutations'].items()}, sort_keys=True))


if __name__ == '__main__':
    main()
