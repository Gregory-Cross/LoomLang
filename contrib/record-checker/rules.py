"""The names of the rules and their pages.

The rules themselves stand where the expected line is made. This table says for each member of a line
which rule fixes it, so that a wrong member can be reported with its rule and page. Pages:
EDITION.md and BYTE-CASES.md are those of compiler/m2/editions/E3, and "contract" with a number is that
entry of `contract` in descriptor.json there. PROGRAM-INPUT.md is in reference/ocaml. GAPS.md is the list
beside this file. It says what a page leaves open and what the reference prints there.
"""

SOURCES = {
    # the record as a whole
    'no-record': 'EDITION.md, E3-d, "Validate document first" and "Several grounds use the existing exact-count diagnostic"; GAPS.md, B8',
    'too-short': 'EDITION.md, E3-e, "Never turn incomplete into return"; PROGRAM-INPUT.md, "An admitted run writes one private-event per reached event"',
    'after-the-end': 'EDITION.md, E3-e, "B08 comparer"; PROGRAM-INPUT.md, "then one public-projection"',
    'next-line': 'EDITION.md, E3-b, "Obtain children in written order", and E3-c on lets, analyses and rules',
    # the bytes
    'line-end': 'EDITION.md, E3-d, "Byte convention for E3-d and E3-e"',
    'utf-8': 'EDITION.md, E3-d, "Byte convention for E3-d and E3-e"',
    'json': 'EDITION.md, E3-d, "Byte convention for E3-d and E3-e"',
    'canonical-bytes': 'EDITION.md, E3-d, "Byte convention for E3-d and E3-e"',
    # members
    'unknown-member': 'EDITION.md, E3-e, "Members of the lines between the events"; GAPS.md, A1',
    'missing-member': 'EDITION.md, E3-e, "Members of the lines between the events"; GAPS.md, A1',
    'labels': 'PROGRAM-INPUT.md, The document, "batch, start"; EDITION.md, E3-e',
    'observer': 'EDITION.md, opening, "A purchase fixes a start and one observer", and E3-d',
    'start-context': 'EDITION.md, E3-e, "In start_context use offered and selection arrays"',
    'site': 'EDITION.md, opening, "A site is a written expression within a definition", and E3-e, "A site joins definition and occurrence with a dot"',
    'visit-count': 'EDITION.md, opening, "A visit counts reaches of one site across the run"',
    'activation-number': 'EDITION.md, opening, "Activations are numbered from 1", and E3-e, "The top entry event has activation null"',
    'commit-count': 'EDITION.md, E3-e, "committed_prefix counts committed events through the boundary"; GAPS.md, A4',
    'balance': 'EDITION.md, E3-b, "For a known request (w,c) ...", and E3-e, "committed_pair sums their debits"; GAPS.md, A4',
    'price': 'EDITION.md, E3-b, the table; GAPS.md, A12',
    'debit': 'EDITION.md, E3-b, "Failure pays nothing", and E3-e; GAPS.md, A5',
    'deficits': 'EDITION.md, E3-b, "preserve both positive parts of (w-W,c-C), work first", and E3-e, "Use [work,construction] for all pairs"',
    'funding': 'EDITION.md, E3-b, "Check pairs before holding, or work alone for work-only events"; contract 50',
    'possible-widths': 'EDITION.md, E3-b, "Possible construction widths S for Add are ..."; GAPS.md, A8',
    'hold': 'EDITION.md, E3-e, "every paid event of these two names has exactly one FullHold fragment"; GAPS.md, A6',
    'digit-reads': 'EDITION.md, E3-b, "Equal widths scan from m-1 down" and "Natural arithmetic alone measures after work funding"; GAPS.md, A9',
    'position-check': 'EDITION.md, E3-b, "For get, fund the common request before deciding the position"; GAPS.md, A9',
    'result': 'EDITION.md, E3-b, the table, "Condition and action"; GAPS.md, A13',
    'name': 'EDITION.md, E3-c, "Seed every catalogue natural ..."; README.md, "The new names"',
    'supplier': 'EDITION.md, E3-c, "Accept bare none in fields, payloads, subjects and written call arguments"; contract 76; GAPS.md, A7',
    'binding': 'EDITION.md, E3-c, "A read of a let binder ... carries bound_at_prefix"; GAPS.md, A11 and A16',
    'source': 'EDITION.md, E3-c, "A read of a let binder ... carries bound_at_prefix"; GAPS.md, A11 and E1',
    'waiting-frames': 'contract 92, "Retain all pending argument, primitive and formation frames"; GAPS.md, A10',
    'stop': 'EDITION.md, E3-e, "The exact after strings are ..."; GAPS.md, A3',
    'steps': 'EDITION.md, E3-b, "Natural arithmetic alone measures ...", and E3-e; GAPS.md, A2',
    'analysis': 'EDITION.md, E3-c, "Enter analysis once per reach", and E3-e, the table of transitions; GAPS.md, A16',
    'rule-selection': 'EDITION.md, E3-c, "Try ordered complete heads from zero each activation", and E3-e, the table of transitions; GAPS.md, A16',
    'always-empty': 'EDITION.md, E3-e, "empty request_prefix, fragments and hold lists"; GAPS.md, A1',
    'projection': 'EDITION.md, E3-e, "Use result for returned content, stop with axis for a cut ..."',
    'projection-reads': 'EDITION.md, E3-e, "The projection\'s accesses follow the text"; GAPS.md, A17',
    'sample': 'EDITION.md, E3-e, "Linked-exact adds the selected Commit debit and availability immediately after it"',
    'report': 'EDITION.md, E3-d, "With one ground emit exactly one line", with its table',
}

# The rule of a member. A member that is not named here has the rule of the member around it, and at the
# top the rule of its line.
MEMBERS = {
    'labels': ('batch', 'start'),
    'observer': ('observer',),
    'start-context': ('start_context',),
    'site': ('site', 'definition', 'occurrence'),
    'visit-count': ('visit', 'analysis_visit'),
    'activation-number': ('activation', 'callee_activation'),
    'commit-count': ('committed_prefix', 'committed_prefix_before', 'committed_prefix_after', 'commit_ordinal', 'call_commit_ordinal', 'subject_prefix_before'),
    'balance': ('initial', 'balances_before', 'settled', 'available', 'committed_pair', 'unreserved'),
    'price': ('requested', 'natural_add_price', 'natural_sub_price', 'b8_price', 'wrong_kind_add_price', 'wrong_kind_sub_price', 'operand_headers', 'contribution_reads'),
    'debit': ('attempted_debit', 'debit_attempted', 'event_debit', 'latest_debit', 'debit'),
    'deficits': ('deficits', 'deficit'),
    'funding': ('affordable', 'work_affordable', 'construction_affordable', 'size_pass'),
    'possible-widths': ('width_evidence',),
    'hold': ('holds_reached', 'holds_consumed', 'holds_released', 'outstanding', 'pair', 'replaces'),
    'digit-reads': ('digit_reads', 'order_witness'),
    'position-check': ('in_range', 'tuple', 'index', 'value'),
    'result': ('primitive', 'publication', 'header', 'natural', 'binary_digits', 'width', 'construction', 'route', 'result_source', 'payload_source'),
    'name': ('reference', 'slots', 'obtained_reference', 'interned', 'subject_reference', 'argument_reference', 'argument_references'),
    'supplier': ('paid_event', 'origin', 'initializer_paid_event', 'initializer_origin', 'argument_paid_event', 'argument_origin', 'subject_origin', 'prepayment', 'ready_arguments'),
    'binding': ('bindings', 'binding', 'binder', 'bound_at_prefix', 'bound_by_commit', 'let_site'),
    'source': ('source',),
    'waiting-frames': ('pending_arguments', 'pending_construction', 'pending_primitives', 'pending_loops'),
    'stop': ('stop', 'terminal'),
    'steps': ('fragments', 'phase'),
    'rule-selection': ('rejected', 'selected'),
    'always-empty': ('held_account', 'request_prefix', 'trail_prefix'),
    'projection': ('projection',),
    'projection-reads': ('private_projection_accesses',),
    'sample': ('selected_debit',),
    'report': ('report',),
}
RULE_OF = {member: rule for rule, members in MEMBERS.items() for member in members}
LINES = {'let-extension': 'binding', 'analysis-enter': 'analysis', 'analysis-select': 'analysis', 'analysis-subject-cut': 'analysis', 'rule-selection': 'rule-selection'}
WHOLE = ('start_context', 'private_projection_accesses', 'report')      # one rule for everything inside
FIRST = ('kind', 'transition', 'event', 'definition', 'occurrence', 'site', 'visit', 'activation', 'start_context', 'initial', 'balances_before', 'committed_prefix_before',
         'source', 'requested', 'deficits', 'phase', 'body', 'fragments')


def order(name):
    """Causes are judged before what follows from them: which step a line shows, where it starts from, what
    it asks for, and how it goes on. A wrong price also makes the balances wrong, but the price is reported."""
    return FIRST.index(name) if name in FIRST else len(FIRST), name


def rule_at(line, path):
    """The rule of the innermost member of the path that the table names."""
    names = [part for part in path if type(part) is str]
    if names[0] == 'projection':
        return 'sample' if names[1:2] in (['available'], ['selected_debit']) else 'projection'
    if names[0] in WHOLE:
        return RULE_OF[names[0]]
    of_the_line = LINES.get(line.get('transition'), 'steps')
    found = [RULE_OF[name] for name in reversed(names) if name in RULE_OF]
    if 'event' not in line:     # headers here are what an analysis or a head has read, and a body is what it chose
        found = [] if 'body' in names else [rule for rule in found if rule not in ('price', 'result')]
    elif found[:1] == ['result'] and 'price' in found:      # a width or a route that a price is made of
        return 'price'
    return found[0] if found else of_the_line
