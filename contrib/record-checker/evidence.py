"""What an event shows of its operands, its price and its result: the parts of its fragments.

What is read, in which order, and what it means is settled by the pages (EDITION.md, E3-b;
contract 48 to 54). How it is written is not. That part follows what the reference prints,
as GAPS.md records under A2, A8, A9, A12, A13 and E2.
"""
from values import width


def place(site):
    return {'definition': site.definition, 'occurrence': site.occurrence, 'site': site.name}


def header(value):
    """What a look at the head of a value shows: its kind, and arity or full tag."""
    if value.kind == 'natural':
        return {'kind': 'natural'}
    if value.kind == 'tuple':
        return {'kind': 'tuple', 'arity': len(value.fields)}
    return {'kind': 'case', 'choice': value.choice, 'count': value.count, 'alternative': value.number}


def contribution_read(position, value):
    """A field or a payload is read once, when it is received (EDITION.md, E3-b, "Obtain children in written order")."""
    return {'access': 'argument-contribution', 'phase': 'OperandObtained', 'position': position, 'reference': value.name, 'contribution': value.contribution}


# Quote

def operand_headers(form, values):
    """The primitives, get and length read their operands at Quote, left then right."""
    shown = []
    for position, value in enumerate(values, 1):
        read = {'access': 'operand-header', 'phase': 'Quote', 'position': position, 'reference': value.name, 'kind': value.kind, 'contribution': value.contribution}
        if value.kind == 'natural':
            read['width'] = value.contribution
        elif value.kind == 'tuple' and form == 'length':        # the price of length is the width of the arity
            read['arity'] = len(value.fields)
        shown.append(read)
    return shown


def price(form, quote):
    """The terms of the price of a primitive, under the member name that its operation has."""
    a, b = quote.amounts
    if quote.row.endswith('wrong-kind'):
        terms = {'route': 'wrong-kind', 'alpha': a + b, 'contributions': [a, b], 'R': 0, 'T': 0, 'gamma': 1}
        return {'b8_price' if form == 'compare' else 'wrong_kind_%s_price' % form: terms}
    m, p = max(a, b), quote.p
    if form == 'compare':
        gamma = 1 + 2 * m if a == b else 1
        return {'b8_price': {'route': 'natural-compare', 'a': a, 'b': b, 'alpha': a + b, 'm': m, 'p': p, 'R': 3, 'T': 4 * p, 'gamma': gamma}}
    r = m + 1 if form == 'add' else a
    return {'natural_%s_price' % form: {'left_width': a, 'right_width': b, 'm': m, 'p': p, 'R': r, 'T': 4 * p, 'work': quote.work}}


# The widths that a sum or a difference can have, when its work can't be paid

def width_evidence(form, quote, available, bound_to):
    """EDITION.md, E3-b, "Keep D={max(0,s'-C) for s' in S} ..."."""
    low, high = quote.widths
    least, most = (max(0, size - available) for size in (low, high))
    return {
        'possible_widths': image(quote.widths_form, low, high), 'exact_width': low if low == high else None,
        'deficit_image': image(quote.widths_form, least, most), 'exact_deficit': least if least == most else None, 'minimum': least,
        'classification': 'sufficient' if most == 0 else 'short' if least > 0 else 'undetermined',
        'symbolic_deficit': {'C': available, 'price_row': form, 'expression': 'max(0,bits(%s)-C)' % ('left+right' if form == 'add' else 'max(left-right,0)'), **bound_to}}


def image(form, low, high):
    """The page writes some of these as sets of one or two numbers and some as intervals. So does the record, but not
    always the same ones (GAPS.md, F2)."""
    if form == 'interval':
        return {'kind': 'interval', 'lower': low, 'upper': high}
    return {'kind': 'set', 'members': [low] if low == high else [low, high]}


# Reading digits

def digits(value):
    """The binary digits of a natural, the lowest first."""
    return format(value.number, 'b')[::-1]


def size_pass(values):
    """All positions of both operands, from the lowest up, left before right, each where it has that digit."""
    left, right = values
    of_left, of_right = digits(left), digits(right)
    reads = []
    for index in range(max(len(of_left), len(of_right))):
        for position, value, its in ((1, left, of_left), (2, right, of_right)):
            if index < len(its):
                reads.append({'position': position, 'reference': value.name, 'index': index, 'digit': int(its[index])})
    return reads


def order_witness(values):
    """Different widths decide alone. Equal ones are scanned from the highest digit down to the first
    difference, or through the lowest (EDITION.md, E3-b, "Equal widths scan ..."; contract 54)."""
    left, right = values
    if left.contribution != right.contribution:
        return {'method': 'width', 'widths': [left.contribution, right.contribution], 'digit_reads': []}
    of_left, of_right = digits(left), digits(right)
    reads, difference = [], None
    for index in reversed(range(len(of_left))):
        for position, value, its in ((1, left, of_left), (2, right, of_right)):
            reads.append({'position': position, 'reference': value.name, 'index': index, 'digit': int(its[index]), 'sweep': 'compare'})
        if of_left[index] != of_right[index]:
            difference = index
            break
    return {'method': 'digits', 'digit_reads': reads, 'first_difference': difference}


def position_check(values):
    """Get on a tuple and a natural, under the hold. The index is not read if its width already
    puts it outside (EDITION.md, E3-b, "Skip the index body at j=0 or bits(i)>bits(j)")."""
    subject, index = values
    arity = len(subject.fields)
    reads = []
    if arity and index.contribution <= width(arity):
        reads.append({'access': 'index-value', 'phase': 'PositionCheck', 'position': 2, 'reference': index.name, 'value': index.number})
    return {'phase': 'PositionCheck', 'tuple': subject.name, 'index': index.name, 'arity': arity, 'in_range': index.number < arity, 'accesses': reads}


# Stage: the result, as it is prepared under the hold. The Commit publishes the same members.

def staged(quote, values, result, admitted):
    """`result` has its name already. What the naming adds to it (`interned`) is not known here."""
    row = quote.row
    shown = {'reference': result.name}
    if row in ('tuple.form', 'case.form'):
        return {**shown, 'header': header(result), 'slots': slots(result)}
    if row in ('add.natural', 'sub.natural'):
        reads = [{'access': 'natural-payload', 'phase': 'Stage', 'position': position, 'reference': value.name} for position, value in enumerate(values, 1)]
        return {**shown, 'accesses': reads, 'natural': result.number, 'binary_digits': digits(result)[::-1], 'width': result.contribution}
    if row in ('compare.same-width', 'compare.different-width'):
        return {**shown, 'header': header(result), 'slots': slots(result), 'construction': 2, 'order_witness': order_witness(values),
                'payload_source': {'kind': 'admitted-empty-tuple', 'reference': admitted.empty_tuple.name}}
    if row in ('add.wrong-kind', 'sub.wrong-kind', 'compare.wrong-kind'):
        return {**shown, 'construction': 0}
    shown.update(accesses=[], route=ROUTES[row], result_source={'kind': SOURCES[row], 'reference': result.name})
    if row == 'length.tuple':
        shown.update(arity=result.number, width=result.contribution)
    if row == 'get.inside':             # the one slot that is read, counted from zero
        shown['accesses'] = [{'access': 'field-slot', 'phase': 'Stage', 'position': 1, 'reference': values[0].name, 'index': values[1].number, 'obtained_reference': result.name}]
    return shown


def slots(value):
    return [field.name for field in value.fields] if value.kind == 'tuple' else [value.payload.name]


ROUTES = {
    'get.inside': 'in-range', 'get.outside': 'out-of-range', 'get.wrong-kind': 'wrong-kind', 'length.tuple': 'tuple', 'length.wrong-kind': 'wrong-kind',
    'add.natural': 'natural-add', 'sub.natural': 'natural-sub', 'compare.same-width': 'natural-compare', 'compare.different-width': 'natural-compare',
    'add.wrong-kind': 'wrong-kind', 'sub.wrong-kind': 'wrong-kind', 'compare.wrong-kind': 'wrong-kind'}
SOURCES = {
    'get.inside': 'field-slot', 'get.outside': 'admitted-none', 'get.wrong-kind': 'admitted-none', 'length.tuple': 'arity', 'length.wrong-kind': 'admitted-none',
    'add.natural': 'constructed-sum', 'sub.natural': 'constructed-difference', 'compare.same-width': 'order-case', 'compare.different-width': 'order-case',
    'add.wrong-kind': 'admitted-none', 'sub.wrong-kind': 'admitted-none', 'compare.wrong-kind': 'admitted-none'}


def primitive(quote, result, is_funded):
    """The member `primitive` of add, sub and compare. `result` is None unless the event is paid. Under
    the hold only add and sub of naturals name their route already. A paid comparison of naturals has
    no position_check, all others say that there was none."""
    row = quote.row
    shown = {'position_check': 'unreached', 'route': 'unreached', 'result_source': 'unreached'}
    if result or is_funded and quote.check == 'sizing':
        shown['route'] = ROUTES[row]
    if result:
        shown['result_source'] = {'kind': SOURCES[row], 'reference': result.name}
        if shown['route'] == 'natural-compare':
            del shown['position_check']
    return shown
