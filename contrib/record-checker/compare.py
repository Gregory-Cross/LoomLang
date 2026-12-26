"""One given line against the line that the rules ask for.

The bytes of the right line are fixed (EDITION.md, E3-d, "Byte convention"), so equal bytes settle the
matter: then every member was judged, and none is unknown. Only if they differ is the given line read,
to name the first member that is wrong and its rule.
"""
import json

import rules

write = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(',', ':'), check_circular=False).encode


def canonical(line):
    """Sorted names, no spaces, plain UTF-8, one LF. Python sorts names by code points, which is the
    order of their UTF-8 bytes. Only quote and backslash could need an escape, and no document has them."""
    return write(line).encode() + b'\n'


class Numeral(str):
    """A number as it is written. Numbers of a line are compared, never calculated with."""


class NotReadable(Exception):
    pass


def read(text):
    try:
        return json.loads(text, object_pairs_hook=read_object, parse_int=read_natural, parse_float=no_natural, parse_constant=no_natural)
    except ValueError as error:
        raise NotReadable('the line is not one JSON object: %s' % error) from None
    except RecursionError:
        raise NotReadable('the line is nested far deeper than any line of a record') from None


def read_object(pairs):
    members = {}
    for name, value in pairs:
        if name in members:
            raise NotReadable('the member %s stands twice in one object' % shown(name))
        members[name] = value
    return members


def read_natural(digits):
    if digits.startswith('-'):
        no_natural(digits)
    return Numeral(digits)


def no_natural(text):
    raise NotReadable('%s stands where only a natural can stand' % text[:40])


def examine(given, right):
    """(rule, problem): the first thing that is wrong with a line that differs from the right one."""
    at = next((at for at, (one, other) in enumerate(zip(given, right)) if one != other), min(len(given), len(right)))
    if not given.endswith(b'\n'):
        if at == len(given):
            return 'line-end', 'the line stops without LF after %d bytes' % at
        return 'line-end', 'no LF comes within the first %d bytes, and byte %d is already wrong' % (len(given), at + 1)
    try:
        text = given[:-1].decode('utf-8')
        line = read(text)
    except UnicodeDecodeError as error:
        return 'utf-8', 'the line is not UTF-8: %s at byte %d' % (error.reason, error.start + 1)
    except NotReadable as error:
        return 'json', str(error)
    if type(line) is not dict:
        return 'json', 'the line is not a JSON object'
    expected = read(right.decode())
    here, wanted = summary(line), summary(expected)
    if here != wanted and any(name in line and name in expected and line[name] != expected[name] for name in ('kind', 'transition', 'event', 'definition', 'occurrence')):
        return 'next-line', 'here stands %s, but the run asks for %s' % (here, wanted)
    difference = first_difference(expected, line, ())
    if difference:
        path, rule, problem = difference
        return rule or rules.rule_at(expected, path), problem
    return 'canonical-bytes', 'all members are right, but byte %d is not in the one form that a record has: sorted names, no spaces, no needless escapes' % (at + 1)


def observer_of(given):
    """The observer that a line names, or None if it can't be read."""
    try:
        line = read(given.decode('utf-8'))
    except (NotReadable, UnicodeDecodeError):
        return None
    return line.get('observer') if type(line) is dict else None


def summary(line):
    """Which step a line shows, in a few words."""
    what = line.get('event') if line.get('kind') == 'private-event' else line.get('transition') if line.get('kind') == 'private-structure' else line.get('kind')
    if 'occurrence' not in line:
        return shown(what)
    return '%s at %s of %s' % (shown(what), shown(line['occurrence']), shown(line.get('definition')))


def first_difference(expected, given, path):
    """(path, rule or None for the rule of the member, problem), or None. The depth of the expected line
    is small and fixed, so this may call itself."""
    if type(expected) is not type(given):
        return path, None, '%s is %s, but must be %s' % (written(path), shown(given), shown(expected))
    if type(expected) is dict:
        for name in sorted(expected, key=rules.order):
            if name not in given:
                return path + (name,), 'missing-member', '%s is missing' % written(path + (name,))
            difference = first_difference(expected[name], given[name], path + (name,))
            if difference:
                return difference
        unknown = [name for name in given if name not in expected]
        if unknown:
            return path, 'unknown-member', '%s has the member %s, which no rule knows here' % (written(path), shown(unknown[0]))
        return None
    if type(expected) is list:
        for at, (one, other) in enumerate(zip(expected, given)):
            difference = first_difference(one, other, path + (at,))
            if difference:
                return difference
        if len(expected) != len(given):
            is_cut = len(given) < len(expected) and path[0] == 'private_projection_accesses'     # see projection.py: not all of them are here
            return path, None, '%s has %d entries, but must have %s' % (written(path), len(given), 'more' if is_cut else len(expected))
        return None
    if expected != given:
        start = 0
        if type(given) in (str, Numeral):       # long texts are shown from a little before the place where they differ
            start = max(0, next((at for at, (one, other) in enumerate(zip(expected, given)) if one != other), min(len(expected), len(given))) - 40)
        return path, None, '%s is %s, but must be %s%s' % (written(path), shown(given, start), shown(expected, start), ', shown from character %d on' % (start + 1) if start else '')
    return None


def written(path):
    """fragments[3].reference"""
    return ''.join('[%d]' % part if type(part) is int else '.' + part for part in path).lstrip('.') or 'the line'


def shown(value, start=0):
    """A value of a line, cut to a readable length. A text or a number is shown from `start` on."""
    if type(value) is Numeral:
        text = str(value)[start:]
    elif type(value) is str:
        text = write(value[start:])
    elif type(value) is list and all(type(each) in (Numeral, str) for each in value):
        text = '[%s]' % ','.join(shown(each) for each in value[:10]) if len(value) <= 10 else 'a list of %d' % len(value)
    elif type(value) is list:
        text = 'a list of %d' % len(value)
    elif type(value) is dict and value:
        text = 'an object with ' + ', '.join(write(name) for name in list(value)[:4])
    else:
        text = write(value)
    return text if len(text) <= 90 else text[:80] + ' ...'
