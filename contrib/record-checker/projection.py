"""The last line: what the run gave, as its observer sees it. EDITION.md, E3-e.

A value can be written out in a text that is far longer than everything else in the run, because a part
that is held once is written at each place where it occurs. So the caller says how long the given line
is, and nothing is written out much further than that. A line that is shorter than the text is wrong anyway.
"""


def at_most(pieces, size, least=len):
    """The pieces up to the first that comes after more than `size` characters. `least` gives a length
    that a piece has at least when it is written."""
    taken, length = [], 0
    for piece in pieces:
        if length > size:
            break
        taken.append(piece)
        length += least(piece)
    return taken


def printed(value):
    """The pieces of the printed form, from left to right: ⟨1,option.0(⟨⟩)⟩."""
    waiting = [value]
    while waiting:
        item = waiting.pop()
        if type(item) is str:
            yield item
        elif item.kind == 'natural':
            yield str(item.number)
        elif item.kind == 'tuple':
            yield '⟨'
            waiting.append('⟩')
            for position, field in reversed(list(enumerate(item.fields))):
                waiting.append(field)
                if position:
                    waiting.append(',')
        else:
            yield '%s.%d(' % (item.choice, item.number)
            waiting += [')', item.payload]


def shown(value, size):
    """A natural is a JSON number, a tuple or a case is its printed form."""
    return value.number if value.kind == 'natural' else ''.join(at_most(printed(value), size))


def accesses(value, observer, marks):
    """The reads, in the order of the printed form: a header, then for each position its slot and at once
    the reads of what it holds. Slots count from one (GAPS.md, A17)."""
    waiting = [(value, None, None)]
    while waiting:
        value, holder, position = waiting.pop()
        read = {'phase': 'Projection', 'observer': observer, **marks}
        if holder:
            yield {**read, 'access': 'construction-slot', 'reference': holder.name, 'position': position, 'obtained_reference': value.name}
            waiting.append((value, None, None))
        elif value.kind == 'natural':
            yield {**read, 'access': 'natural-payload', 'reference': value.name}
        else:
            yield {**read, 'access': 'construction-header', 'reference': value.name}
            inner = value.fields if value.kind == 'tuple' else (value.payload,)
            waiting.extend((each, value, at) for at, each in reversed(list(enumerate(inner, 1))))


def projection(observer, ending, sample, size):
    """`ending` is ('result', value), ('stop', stop object) or ('failure', definition, values).
    `sample` is the debit and the balances that linked-exact buys, None for the ordinary observer."""
    kind = ending[0]
    shows = {'public_actions': [], 'later_readable_state': {}}
    reads = []
    if kind == 'result':
        shows['result'] = shown(ending[1], size)
        reads = accesses(ending[1], observer, {})
    elif kind == 'stop':        # only the axis of a refusal, or the cause of an interruption
        shows['stop'] = {name: ending[1][name] for name in ('axis', 'cause') if name in ending[1]}
    else:
        _, definition, values = ending
        shows['failure'] = {'held': [], 'payload': {'definition': definition.name, 'arguments': [shown(value, size) for value in values]}}
        reads = (read for at, value in enumerate(values, 1) for read in accesses(value, observer, {'failure_argument': at}))
    if sample:
        shows['selected_debit'], shows['available'] = sample
    return {'kind': 'public-projection', 'projection': shows, 'private_projection_accesses': at_most(reads, size, lambda read: 80)}
