"""What is decided before entry: the grounds on which a start is refused, the report of a single
ground, and the screen for analyses below an operand.

EDITION.md, E3-d. Several grounds, or a start that the screen refuses, give no record. One ground
gives one line. Nothing here depends on the order in which grounds are found.
"""
from itertools import islice

from document import PRIMITIVES, DocumentError, children, children_first

MOST = 100_000          # contract 36: visits, fresh labels and grounds of the root walks, each on its own


class Ground:
    __slots__ = ('category', 'cause', 'locus', 'extras')

    def __init__(self, category, cause, locus, **extras):
        self.category, self.cause, self.locus, self.extras = category, cause, locus, extras


def report(start, observer, ground):
    """The one line of a start with one ground. EDITION.md, E3-d, "With one ground emit exactly one line"."""
    return {
        'batch': start.batch, 'start': start.start, 'observer': observer, 'kind': 'pre-entry',
        'report': {
            'category': ground.category, 'cause': ground.cause, 'detail': ground.cause, 'phase': 'pre-entry',
            'subject': {'kind': 'program', 'program': start.context['program']}, 'locus': ground.locus, **ground.extras}}


def grounds(start, observer):
    """All grounds, but of those along the roots at most two: more than one ends without a report anyway.
    DocumentError if a walk of the roots is too long."""
    walked = list(islice(grounds_of_roots(start), 2))
    found = grounds_of_the_offer(start)
    if observer == 'linked-exact':
        found += grounds_of_the_selection(start)
    found += grounds_of_declarations(start) + walked
    for definition in start.definitions.values():
        for site in definition.sites.values():
            found += grounds_of_a_site(start, site)
        if definition.rules is not None:
            found += grounds_of_rules(start, definition)
    return found


# Configuration, the handle and the selection

def grounds_of_the_offer(start):
    found = []
    if not ('W' in start.grant and 'C' in start.grant):     # one ground for W, C or both
        found.append(Ground('configuration', 'missing-required-grant', {'kind': 'export', 'export': start.context['export']}))
    if start.offered[0] not in start.admissions:
        found.append(Ground('admission', 'unadmitted-handle', {'kind': 'handle', 'admission_map': start.context['admission_map'], 'offered': start.offered}))
    return found


def grounds_of_the_selection(start):
    """Only the linked-exact observer buys an event, so the ordinary one ignores these faults."""
    name, occurrence, visit = start.selection
    locus = {'kind': 'selection', 'selection': start.selection}
    found = []
    if visit == 0:
        found.append(Ground('configuration', 'visit-zero', locus))
    definition = start.definitions.get(name)
    if definition and occurrence == 'entry':
        if definition is not start.entry:
            found.append(Ground('admission', 'structural-selection', locus))
    elif not definition or occurrence not in definition.sites:
        found.append(Ground('configuration', 'unknown-occurrence', locus))
    elif definition.sites[occurrence].form in ('let', 'case_of'):
        found.append(Ground('admission', 'structural-selection', locus))
    return found


def grounds_of_declarations(start):
    found, earlier = [], set()
    for position, (name, _) in enumerate(start.declarations):
        locus = {'kind': 'declaration', 'declaration_position': position}
        if name in ('option', 'order', 'truth'):
            found.append(Ground('admission', 'built-in-choice-redeclared', locus, choice=name))
        if name in earlier:
            found.append(Ground('admission', 'duplicate-choice-declaration', locus, choice=name))
        earlier.add(name)
    return found


# The catalogue values that the roots lead to. EDITION.md, E3-d, "For each root path ..."; contract 34 and 36.

def faults(start, label):
    """The causes that one catalogue case gives, on every path that comes to it."""
    entry = start.pool[label]
    if entry[0] != 'case':
        return []
    _, choice, count, number, _ = entry
    found = []
    if start.choices.get(choice, 'undeclared') not in (None, count):        # None: declared, but not once
        found.append('choice-descriptor-outside-program')
    if number >= count:
        found.append('root-case-number-out-of-range')
    return found


def grounds_of_roots(start):
    """The grounds along every path from a root. The offered value and the literals share one bound,
    where each visit counts. The reserved roots have two others: labels, each once, and grounds."""
    roots = []
    if start.offered[0] in start.admissions:
        label = start.admissions[start.offered[0]]
        roots.append((label, {'kind': 'input', 'handle': start.offered[0], 'reference': label}))
    for definition in start.definitions.values():
        for site in definition.sites.values():
            if site.form == 'literal':
                roots.append((site.label, {'kind': 'literal', 'definition': site.definition, 'occurrence': site.occurrence, 'reference': site.label, 'site': site.name}))
    visits, reserved = counts_below(start, start.pool)
    if sum(visits[label] for label, _ in roots) > MOST:
        raise DocumentError('the walk of the offered value and the literals makes more than 100,000 visits')
    if len(children_first(start.pool, start.builtin_pool)) > MOST or sum(reserved[label] for label in start.builtin_pool) > MOST:
        raise DocumentError('the walk of the reserved roots has more than 100,000 labels or grounds')
    roots += [(label, {'kind': 'builtin', 'reference': label}) for label in start.builtin_pool]
    for label, locus in roots:
        for path, cause in faulty_paths(start, label, reserved):
            _, choice, count, number, _ = start.pool[path[-1]]
            yield Ground('admission', cause, locus, alternative=number, catalogue_reference=path[-1], choice=choice, count=count, path=path)


def counts_below(start, labels):
    """For every label: the visits that a walk from it makes, and the grounds that it finds. Both can be
    exponential in the size of the pool, so they stop just above the bound."""
    visits, found = {}, {}
    for label in children_first(start.pool, labels):
        inner = children(start.pool[label])
        visits[label] = min(MOST + 1, 1 + sum(visits[child] for child in inner))
        found[label] = min(MOST + 1, len(faults(start, label)) + sum(found[child] for child in inner))
    return visits, found


def faulty_paths(start, root, found):
    """(labels from the root to a faulty case, its cause). Only ways that lead to a fault are walked."""
    waiting = [(root, None)] if found[root] else []
    while waiting:
        way = label, _ = waiting.pop()
        for cause in faults(start, label):
            yield labels_along(way), cause
        waiting.extend((child, way) for child in children(start.pool[label]) if found[child])


def labels_along(way):
    path = []
    while way:
        label, way = way
        path.append(label)
    return path[::-1]


# Written constructors and analyses. EDITION.md, E3-d, "For written tags use the resolved count."

def grounds_of_a_site(start, site):
    if site.form == 'case':
        return grounds_of_a_constructor(start, site)
    if site.form == 'case_of':
        return grounds_of_an_analysis(start, site)
    return []


def grounds_of_a_constructor(start, site):
    locus = {'kind': 'constructor', 'definition': site.definition, 'occurrence': site.occurrence}
    if site.choice not in start.choices:
        return [Ground('admission', 'undeclared-choice', locus, choice=site.choice, alternative=site.number)]
    if site.count is not None and site.number >= site.count:
        return [Ground('admission', 'case-number-out-of-range', locus, choice=site.choice, alternative=site.number, count=site.count)]
    return []


def grounds_of_an_analysis(start, site):
    locus = {'kind': 'occurrence', 'definition': site.definition, 'occurrence': site.occurrence}
    found = []
    if site.choice not in start.choices:
        found.append(Ground('admission', 'undeclared-analysis-choice', locus, choice=site.choice))
    count = site.count
    known = {} if count is None else {'count': count}
    numbers = set()
    for position, (number, _) in enumerate(site.branches):
        where = {'choice': site.choice, 'position': position, 'alternative': number, **known}
        if number in numbers:
            found.append(Ground('admission', 'duplicate-branch-number', locus, **where))
        if count is not None and number >= count:
            found.append(Ground('admission', 'branch-number-out-of-range', locus, **where))
        numbers.add(number)
    if count is not None and site.otherwise is None and sum(number < count for number in numbers) < count:
        found.append(Ground('admission', 'incomplete-case-coverage', locus))
    if start.profile == 'a3a-pair':
        found.append(Ground('profile', 'missing-operation-row', locus, operation='analysis', profile=start.profile))
    return found


# Rules

def grounds_of_rules(start, definition):
    locus = {'kind': 'definition', 'definition': definition.name}
    found = []
    if not definition.rules:
        found.append(Ground('admission', 'empty-rule-definition', locus))
    if start.profile == 'a3a-pair':
        found.append(Ground('profile', 'missing-operation-row', locus, operation='rule-selection', profile=start.profile))
    for at, rule in enumerate(definition.rules):
        head = {'kind': 'rule-head', 'definition': definition.name, 'rule': at}
        if len(rule.patterns) != len(definition.parameters):
            found.append(Ground('admission', 'rule-head-arity', head, expected=len(definition.parameters), observed=len(rule.patterns)))
        found += grounds_of_patterns(start, rule, head)
    return found


def grounds_of_patterns(start, rule, head):
    """Parameters count from one, the depth in a pattern from zero, from the outside inwards."""
    found, variables = [], set()
    for position, pattern in enumerate(rule.patterns, 1):
        for level, (choice, count, number) in enumerate(pattern.constructors):
            locus = {**head, 'parameter_position': position, 'payload_depth': level}
            if choice not in start.choices:
                found.append(Ground('admission', 'undeclared-pattern-choice', locus, choice=choice))
            elif count is not None and number >= count:
                found.append(Ground('admission', 'pattern-alternative-out-of-range', locus, choice=choice, alternative=number, count=count))
        if pattern.variable in variables:
            found.append(Ground('admission', 'duplicate-pattern-variable', {**head, 'parameter_position': position, 'payload_depth': len(pattern.constructors)}, variable=pattern.variable))
        if pattern.variable is not None:
            variables.add(pattern.variable)
    return found


# The screen. EDITION.md, E3-d, "B14 starts at entry"; contract 132.

def live_sites(definition):
    """All sites of a root. Of rules, the bodies up to the first head that matches everything."""
    bodies = []
    if definition.rules is None:
        bodies.append(definition.root)
    else:
        for rule in definition.rules:
            bodies.append(rule.body)
            if rule.is_unconditional():
                break
    while bodies:
        site = bodies.pop()
        yield site
        bodies.extend(dict.fromkeys(site.parts))        # a primitive may name one site twice


def analysis_below_an_operand(start):
    """The name of a live site of a reached definition with an analysis as operand, also through the
    bodies of lets. None if there is none. Such a start has no record, whatever its grant."""
    reached, waiting = {start.entry.name}, [start.entry]
    while waiting:
        for site in live_sites(waiting.pop()):
            if site.form == 'call' and site.target.name not in reached:
                reached.add(site.target.name)
                waiting.append(site.target)
            if site.form in PRIMITIVES + ('length', 'get'):
                for operand in site.parts:
                    while operand.form == 'let':
                        operand = operand.parts[1]
                    if operand.form == 'case_of':
                        return site.name
    return None
