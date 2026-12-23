"""What each event costs. EDITION.md, E3-b: the table, and "Natural arithmetic alone measures ...".

A price is (work, construction). For add and sub of two naturals the construction is the width of the
result. It is only measured once the work is held, so before that only the widths it can have are known.
"""
from values import Case, Natural, Tuple, width


class Quote:
    """`row` is the row of the table. `check` says how the event is funded:

    work    entry, reads, calls, get and wrong kinds: only work is compared
    pair    formations, compare and length: work first, then construction
    sizing  add and sub of naturals: work, then the size is measured, then construction

    `amounts` are the contributions of the operands, and `p` is the term of that name in the table.
    `widths` are the least and the greatest width that a sum or a difference can have. The page writes
    them as a set or as an interval, and `widths_form` says which."""
    __slots__ = ('row', 'check', 'work', 'construction', 'amounts', 'p', 'widths', 'widths_form')

    def __init__(self, row, check, work, construction, amounts=(), p=None, widths=None, widths_form=None):
        self.row, self.check, self.work, self.construction = row, check, work, construction
        self.amounts, self.p, self.widths, self.widths_form = amounts, p, widths, widths_form


def unit(row):
    """top.entry, local.read, literal.read and call.ordinary: 1 / 0."""
    return Quote(row, 'work', 1, 0)


def quote(form, values):
    """The price of an operation on the values that its operands have returned."""
    amounts = [value.contribution for value in values]
    kinds = [value.kind for value in values]
    if form == 'tuple':                                 # s+j+1 / j+1
        return Quote('tuple.form', 'pair', sum(amounts) + len(values) + 1, len(values) + 1, amounts)
    if form == 'case':                                  # h(v)+2 / 2
        return Quote('case.form', 'pair', amounts[0] + 2, 2, amounts)
    if form == 'length' and kinds == ['tuple']:         # 1+bits(j) / bits(j)
        size = width(len(values[0].fields))
        return Quote('length.tuple', 'pair', 1 + size, size, amounts)
    if form == 'get' and kinds == ['tuple', 'natural']: # 2+bits(i), which is h(t)+h(i)+1, the same as outside
        inside = values[1].number < len(values[0].fields)
        return Quote('get.inside' if inside else 'get.outside', 'work', sum(amounts) + 1, 0, amounts)
    if form in ('length', 'get') or kinds != ['natural', 'natural']:    # the contributions and one / 0
        return Quote(form + '.wrong-kind', 'work', sum(amounts) + 1, 0, amounts)
    return quote_of_naturals(form, *amounts)


def quote_of_naturals(form, a, b):
    m = max(a, b)
    p = width(2 * (a + b + 2))
    if form == 'add':
        return Quote('add.natural', 'sizing', a + b + (m + 1) + 4 * p + 2 * (m + 1), None, (a, b), p, *widths_of_a_sum(a, b))
    if form == 'sub':
        return Quote('sub.natural', 'sizing', a + b + a + 4 * p + 2 * (m + 1), None, (a, b), p, *widths_of_a_difference(a, b))
    if a == b:
        return Quote('compare.same-width', 'pair', a + b + 3 + 4 * p + 1 + 2 * m, 2, (a, b), p)
    return Quote('compare.different-width', 'pair', a + b + 3 + 4 * p + 1, 2, (a, b), p)


def widths_of_a_sum(a, b):
    m = max(a, b)
    return ((a + 1, a + 1) if a == b >= 2 else (m, m + 1)), 'set'


def widths_of_a_difference(a, b):
    if a < b:
        return (1, 1), 'interval'       # the page writes {1} here (GAPS.md, F2)
    if a == b:
        return (1, max(1, a - 1)), 'interval'
    if a == b + 1:
        return (1, a), 'interval'
    return (a - 1, a), 'set'


def result(row, site, values, admitted):
    """What a paid operation returns: a new value, still without a name, or a value that exists already.
    `admitted` is the catalogue with its two constants. EDITION.md, E3-b, column "Condition and action"."""
    if row == 'tuple.form':
        return Tuple(tuple(values))
    if row == 'case.form':
        return Case(site.choice, site.count, site.number, values[0])
    if row == 'length.tuple':
        return Natural(len(values[0].fields))
    if row == 'get.inside':
        return values[0].fields[values[1].number]
    if row in ('get.outside', 'get.wrong-kind', 'length.wrong-kind', 'add.wrong-kind', 'sub.wrong-kind', 'compare.wrong-kind'):
        return admitted.none
    x, y = (value.number for value in values)
    if row == 'add.natural':
        return Natural(x + y)
    if row == 'sub.natural':
        return Natural(max(x - y, 0))
    return Case('order', 3, (x > y) - (x < y) + 1, admitted.empty_tuple)       # less 0, equal 1, greater 2


def measured(row, values):
    """The width of a sum or a difference, as the size pass finds it before anything is formed."""
    x, y = (value.number for value in values)
    return width(x + y if row == 'add.natural' else max(x - y, 0))
