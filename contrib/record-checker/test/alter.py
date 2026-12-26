"""Wrong records, made from true ones.

A start document and an observer fix the record byte for byte, so every record that
differs from the true one is wrong, however small or consistent the difference is.

Three families:
  member     one member of one line is changed, left out or added
  line       lines are missing, doubled, swapped, cut off or taken from elsewhere, or the bytes are not canonical
  neighbour  the true record of another start document, which differs from the given one in one place
"""
import copy
import json
from functools import partial

OTHER_WORDS = {'result': 'failure', 'work': 'construction', 'construction': 'work', 'ordinary': 'linked-exact', 'linked-exact': 'ordinary',
               'matched': 'unmatched', 'unmatched': 'matched', 'branch': 'else', 'else': 'branch', 'WorkCheck': 'ConstructionCheck', 'ConstructionCheck': 'WorkCheck',
               'Commit': 'FullHold', 'FullHold': 'Commit', 'Quote': 'Stage', 'Stage': 'Quote', 'add': 'sub', 'sub': 'add', 'local': 'literal', 'literal': 'local'}


def canonical(line):
    return json.dumps(line, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def kind_of(line):
    return line.get('event') or line.get('transition') or line['kind']


def places(value, path=()):
    """Every place inside a line: (concrete path, value)."""
    items = value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else ()
    for key, inner in items:
        yield path + (key,), inner
        yield from places(inner, path + (key,))


def name_of(path):
    """The place without list positions, so that equal members of different lines have one name."""
    return ''.join('[]' if isinstance(key, int) else '.' + key for key in path).lstrip('.')


def changes(value):
    """(what is done, the wrong value) for one member."""
    if isinstance(value, bool):
        yield 'turned', not value
    elif value is None:
        yield 'zero for null', 0
    elif isinstance(value, int):
        yield 'one more', value + 1
        if value:
            yield 'one less', value - 1
            yield 'zero', 0
        if value > 9:
            yield 'a digit', int(str(value)[:-1] + str((int(str(value)[-1]) + 5) % 10))
        yield 'null for a number', None
        yield 'text for a number', str(value)
    elif isinstance(value, str):
        yield 'another word', OTHER_WORDS.get(value, value + 'x')
        if value:
            yield 'empty text', ''
    elif isinstance(value, list):
        if value:
            yield 'last left out', value[:-1]
            yield 'last doubled', value + value[-1:]
            if value != value[::-1]:
                yield 'turned round', value[::-1]
        else:
            yield 'one added', [0]
    else:
        yield 'a member added', {**value, 'zz': 0}


LEFT_OUT = object()


def put(line, path, wrong):
    """A copy of the line with another value at the path, or with none."""
    line = copy.deepcopy(line)
    container = line
    for key in path[:-1]:
        container = container[key]
    if wrong is LEFT_OUT:
        del container[path[-1]]
    else:
        container[path[-1]] = wrong
    return line


def members(lines):
    """(name of the change, index of the line, a function that gives the wrong line) for every member of every line."""
    for index, line in enumerate(lines):
        kind = kind_of(line)
        yield (kind, '', 'a member added'), index, partial(dict, line, zz=0)
        for path, value in places(line):
            name = name_of(path)
            for what, wrong in changes(value):
                yield (kind, name, what), index, partial(put, line, path, wrong)
            if isinstance(path[-1], str):
                yield (kind, name, 'left out'), index, partial(put, line, path, LEFT_OUT)


def references(lines):
    """Every place that names a value gets the name of another value of the same record. If there is one,
    also that of a formed value that the record has named for the last time on an earlier line."""
    known = []
    last = {json.dumps(value): index for index, line in enumerate(lines) for path, value in places(line)}
    for index, line in enumerate(lines):
        for path, value in places(line):
            if path[-1] in ('reference', 'catalogue_reference', 'obtained_reference', 'argument_reference', 'subject_reference') and value is not None:
                other = next((k for k in reversed(known) if k != value), None)
                if other is not None:
                    yield (kind_of(line), name_of(path), 'the name of another value'), index, partial(put, line, path, other)
                gone = next((k for k in reversed(known) if type(k) is list and k[0] == 'formed' and last[json.dumps(k)] < index), None)
                if gone is not None:
                    yield (kind_of(line), name_of(path), 'the name of a value that is gone'), index, partial(put, line, path, gone)
                if value not in known:
                    known.append(value)


def whole(lines):
    """(name, the wrong record as bytes) for changes of whole lines and of the bytes. lines are the true lines as bytes, without LF."""
    def joined(some):
        return b''.join(line + b'\n' for line in some)
    n = len(lines)
    for i in range(n):
        yield 'a line missing', joined(lines[:i] + lines[i + 1:])
        yield 'a line twice', joined(lines[:i + 1] + lines[i:])
        if i + 1 < n and lines[i] != lines[i + 1]:
            yield 'two neighbouring lines swapped', joined(lines[:i] + [lines[i + 1], lines[i]] + lines[i + 2:])
        if i + 2 < n:
            yield 'two distant lines swapped', joined([lines[n - 1 if k == i else i if k == n - 1 else k] for k in range(n)])
        if i:
            yield 'the record cut off after a line', joined(lines[:i])
            yield 'a line replaced by the one before', joined(lines[:i] + [lines[i - 1]] + lines[i + 1:])
    yield 'nothing at all', b''
    yield 'a line after the end', joined(lines + lines[:1])
    yield 'an empty line after the end', joined(lines) + b'\n'
    yield 'no LF at the end', joined(lines)[:-1]
    yield 'CR LF', joined(lines).replace(b'\n', b'\r\n')
    yield 'a byte order mark', b'\xef\xbb\xbf' + joined(lines)
    yield 'a space after a comma', joined([lines[0].replace(b',', b', ', 1)] + lines[1:])
    yield 'a space at the end of a line', joined([lines[0] + b' '] + lines[1:])
    yield 'a line cut in half', joined(lines[:-1] + [lines[-1][:len(lines[-1]) // 2]])
    first = json.loads(lines[0])
    yield 'members in another order', joined([json.dumps(dict(reversed(list(first.items()))), ensure_ascii=False, separators=(',', ':')).encode()] + lines[1:])
    yield 'a member twice', joined([lines[0][:-1] + b',"visit":1}'] + lines[1:])
    yield 'a number with a leading zero', joined([lines[0].replace(b':1,', b':01,', 1)] + lines[1:])
    yield 'a number as a fraction', joined([lines[0].replace(b':1,', b':1.0,', 1)] + lines[1:])
    yield 'a letter written as an escape', joined([lines[0].replace(b'"batch"', b'"b\\u0061tch"', 1)] + lines[1:])


def renamed(lines):
    """Consistent renaming: every formed value gets the next number, in all lines."""
    def up(value):
        if isinstance(value, list):
            return ['formed', value[1] + 1] if len(value) == 2 and value[0] == 'formed' and type(value[1]) is int else [up(v) for v in value]
        return {k: up(v) for k, v in value.items()} if isinstance(value, dict) else value
    return [up(line) for line in lines]


def neighbours(document, reached):
    """(what differs, another start document) with one difference each. `reached` has the (definition, site)
    that the run came to: at the others another literal hardly ever changes the record, so one is enough."""
    start = json.loads(document)

    def other(what, make):
        changed = copy.deepcopy(start)
        make(changed)
        return what, json.dumps(changed, ensure_ascii=False, separators=(',', ':')).encode()
    for label, entry in start['pool'].items():
        if isinstance(entry, int):
            yield other('a number of the pool one more', lambda d, l=label, e=entry: d['pool'].__setitem__(l, e + 1))
            yield other('a number of the pool twice as large', lambda d, l=label, e=entry: d['pool'].__setitem__(l, 2 * e + 2))
        elif entry[0] == 'tuple' and entry[1] and entry[1] != entry[1][::-1]:
            yield other('a tuple of the pool turned round', lambda d, l=label, e=entry: d['pool'].__setitem__(l, ['tuple', e[1][::-1]]))
        elif entry[0] == 'case':
            yield other('another alternative in the pool', lambda d, l=label, e=entry: d['pool'].__setitem__(l, e[:3] + [(e[3] + 1) % max(1, e[2])] + e[4:]))
    for axis in ('W', 'C'):
        if axis in start['grant']:
            yield other('one more ' + axis, lambda d, a=axis: d['grant'].__setitem__(a, d['grant'][a] + 1))
            if start['grant'][axis]:
                yield other('one less ' + axis, lambda d, a=axis: d['grant'].__setitem__(a, d['grant'][a] - 1))
    if isinstance(start['context']['schedule'], dict):
        yield other('no interruption', lambda d: d['context'].__setitem__('schedule', 'no-external-interruption'))
        for after in ('before-quote', 'hold', 'commit'):
            yield other('an interruption at another boundary', lambda d, a=after: d['context']['schedule'].__setitem__('after', a))
    else:
        yield other('an interruption', lambda d: d['context'].__setitem__('schedule', {'selection': [d['program']['entry'], 'entry', 1], 'after': 'commit', 'cause': 'timer'}))
    yield other('the selected visit one later', lambda d: d['selection'].__setitem__(2, d['selection'][2] + 1))
    for definition, body in start['program']['definitions'].items():
        def sites(d, name=definition):
            return d['program']['definitions'][name]['sites']
        for key, e in body['sites'].items():
            if e[0] == 'prim':
                for operation in ('add', 'sub', 'compare'):
                    yield other('another operation', lambda d, k=key, o=operation, s=sites: s(d)[k].__setitem__(1, o))
                yield other('operands swapped', lambda d, k=key, s=sites: s(d)[k][2].reverse())
            elif e[0] == 'get':
                yield other('operands swapped', lambda d, k=key, s=sites: s(d).__setitem__(k, ['get', s(d)[k][2], s(d)[k][1]]))
            elif e[0] == 'tuple' and e[1] != e[1][::-1]:
                yield other('fields turned round', lambda d, k=key, s=sites: s(d)[k][1].reverse())
            elif e[0] == 'call' and e[2] != e[2][::-1]:
                yield other('arguments turned round', lambda d, k=key, s=sites: s(d)[k][2].reverse())
            elif e[0] == 'case':
                yield other('another alternative formed', lambda d, k=key, s=sites: s(d)[k].__setitem__(2, s(d)[k][2] + 1 if s(d)[k][2] == 0 else s(d)[k][2] - 1))
            elif e[0] == 'literal':
                others = [label for label in start['pool'] if label != e[1]]
                for label in others if (definition, key) in reached else others[:1]:
                    yield other('another literal', lambda d, k=key, l=label, s=sites: s(d)[k].__setitem__(1, l))
            elif e[0] == 'local' and e[1] != definition + '.' + body['parameters'][0] and 'root' in body:
                yield other('another local', lambda d, k=key, b=definition + '.' + body['parameters'][0], s=sites: s(d)[k].__setitem__(1, b))
            elif e[0] == 'case_of' and len(e[3]) > 1:
                yield other('the numbers of two branches swapped', lambda d, k=key, s=sites: (lambda a: (a[0].__setitem__(0, e[3][1][0]), a[1].__setitem__(0, e[3][0][0])))(s(d)[k][3]))
        if len(body.get('rules', ())) > 1:
            yield other('rules in another order', lambda d, name=definition: d['program']['definitions'][name]['rules'].reverse())
