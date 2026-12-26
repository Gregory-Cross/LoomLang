"""Values and their widths. EDITION.md, E3-b, for the contribution h.

A value refers to the values inside it. Nothing in this checker goes down into a value by recursion,
because values can be nested as deeply as a run is long.
"""


class Natural:
    kind = 'natural'
    __slots__ = ('number', 'contribution', 'name')

    def __init__(self, number, name=None):
        self.number, self.name = number, name
        self.contribution = width(number)


class Tuple:
    kind = 'tuple'
    contribution = 1
    __slots__ = ('fields', 'name')

    def __init__(self, fields, name=None):
        self.fields, self.name = fields, name


class Case:
    """A choice is its name and its count (contract 32)."""
    kind = 'case'
    contribution = 1
    __slots__ = ('choice', 'count', 'number', 'payload', 'name')

    def __init__(self, choice, count, number, payload, name=None):
        self.choice, self.count, self.number, self.payload, self.name = choice, count, number, payload, name


def width(number):
    """bits(x), the binary length, with bits(0) = 1."""
    return number.bit_length() or 1

