"""The heads of a definition by rules, tried on the arguments of a call.

EDITION.md, E3-c, "Try ordered complete heads from zero each activation"; contract 80 (B05).
"""


class Trial:
    """One head on the whole argument vector.

    reads      what was looked at, in order: (parameter position, depth, 'pattern-header', 'slot' or 'empty-payload-header', the value)
    bindings   (parameter position, depth, variable, value), in the order in which they were made
    failure    None, or (parameter position, depth, reason, expected, observed)
    """
    __slots__ = ('reads', 'bindings', 'failure')

    def __init__(self):
        self.reads, self.bindings, self.failure = [], [], None


def try_head(rule, arguments):
    trial = Trial()
    for position, (pattern, value) in enumerate(zip(rule.patterns, arguments), 1):
        trial.failure = match(trial, position, pattern, value)
        if trial.failure:
            break
    return trial


def match(trial, position, pattern, value):
    """Kind and full tag are tested before the slot is followed. A constructor without a child asks for
    the empty tuple as payload, and that fails one below its own depth (EDITION.md, E3-d, "There a payload ...")."""
    for depth, tag in enumerate(pattern.constructors):
        trial.reads.append((position, depth, 'pattern-header', value))
        if value.kind != 'case':
            return position, depth, 'non-case', None, None
        if tag != (value.choice, value.count, value.number):
            return position, depth, 'different-tag', tag, (value.choice, value.count, value.number)
        trial.reads.append((position, depth, 'slot', value))
        value = value.payload
    depth = len(pattern.constructors)
    if pattern.variable is not None:
        trial.bindings.append((position, depth, pattern.variable, value))
        return None
    trial.reads.append((position, depth, 'empty-payload-header', value))
    if value.kind == 'tuple' and not value.fields:
        return None
    return position, depth, 'non-empty-payload', None, None
