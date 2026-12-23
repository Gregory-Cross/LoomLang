"""The start document: read strictly, checked and resolved.

Whatever fails here is a document error. The evaluator then prints no record at all, and it isn't
fixed which of several errors its message names (EDITION.md, E3-d). So the order of the checks is free.

Sources: PROGRAM-INPUT.md, "The document" and "E3 case formation and comparison"; EDITION.md, E3-a;
for the schedule EDITION.md, E3-e.
"""
import json

PROFILES = ('a3a-pair', 'a3b-pair')
BUILT_IN_CHOICES = {'option': 2, 'order': 3, 'truth': 2}
NOT_INTERRUPTED = 'no-external-interruption'
BOUNDARIES = ('before-quote', 'hold', 'commit')
STRUCTURAL = ('let', 'case_of')         # forms without an event of their own
PRIMITIVES = ('add', 'sub', 'compare')
LARGEST = 8_000_000                     # bytes that the evaluator takes
DEEPEST = 64                            # arrays and objects that may be open at once
MARKS = '.(),⟨⟩'                        # not in a declared choice name: they carry the printed form


class DocumentError(Exception):
    """The evaluator refuses this document, with exit status 2 and an empty record."""


class OtherEdition(Exception):
    """The document asks for a profile that is not one of edition 3."""


def need(condition, problem):
    if not condition:
        raise DocumentError(problem)


# The text. PROGRAM-INPUT.md: objects, arrays, strings without escapes, canonical naturals and null.

def read_text(document):
    need(len(document) <= LARGEST, 'the document is longer than 8,000,000 bytes')
    need(b'\\' not in document, 'an escape sequence in a string')
    try:
        value = json.loads(document.decode('utf-8'), object_pairs_hook=read_object, parse_int=read_natural, parse_float=no_number, parse_constant=no_number)
    except (ValueError, RecursionError) as error:       # UnicodeDecodeError and JSONDecodeError are ValueErrors
        raise DocumentError('the document is not in the reader\'s form: %s' % error) from None
    need(depth(value) <= DEEPEST, 'more than 64 arrays and objects are open at once')
    return value


def read_object(pairs):
    members = dict(pairs)
    need(len(members) == len(pairs), 'an object names a member twice')
    return members


def read_natural(digits):
    need(not digits.startswith('-'), 'a negative number')
    return int(digits)


def no_number(text):
    raise DocumentError('%s is not a natural' % text)


def depth(value):
    """How many arrays and objects are open at the deepest place."""
    deepest, open_values = 0, [(value, 1)]
    while open_values:
        inner, level = open_values.pop()
        if isinstance(inner, (dict, list)):
            deepest = max(deepest, level)
            open_values.extend((each, level + 1) for each in (inner.values() if isinstance(inner, dict) else inner))
    return deepest


# Shapes

def is_natural(value):
    return type(value) is int           # the reader lets no negative number through, and true is no natural


def need_members(value, required, where, optional=()):
    need(type(value) is dict, '%s is not an object' % where)
    for name in required:
        need(name in value, '%s has no member %s' % (where, name))
    for name in value:
        need(name in required or name in optional, '%s has the member %s, which this edition does not admit' % (where, name))


def need_string(value, where):
    need(type(value) is str, '%s is not a string' % where)


def need_strings(value, where):
    need(type(value) is list and all(type(each) is str for each in value), '%s is not a list of strings' % where)


def need_name(value, where):
    """A definition, an occurrence, a parameter or a pattern variable."""
    need(type(value) is str and value and '.' not in value, '%s has an empty name or a name with a dot' % where)


def is_place(value):
    """[definition, occurrence, visit], as in the selection and the schedule."""
    return type(value) is list and len(value) == 3 and type(value[0]) is type(value[1]) is str and is_natural(value[2])


# The parts of a resolved program

class Site:
    """One written expression. `parts` are the sites that it names, in written order."""
    __slots__ = ('definition', 'occurrence', 'name', 'form', 'parts', 'binder', 'label', 'target', 'choice', 'count', 'number', 'branches', 'otherwise')

    def __init__(self, definition, occurrence):
        self.definition, self.occurrence = definition, occurrence
        self.name = definition + '.' + occurrence


class Pattern:
    """A constructor has at most one child, so a pattern is a chain: constructors (choice, count, number)
    from the outside inwards, then a variable, or None if the innermost constructor has no child."""
    __slots__ = ('constructors', 'variable')

    def __init__(self, constructors, variable):
        self.constructors, self.variable = constructors, variable


class Rule:
    __slots__ = ('patterns', 'body')

    def __init__(self, patterns, body):
        self.patterns, self.body = patterns, body

    def is_unconditional(self):
        return not any(pattern.constructors for pattern in self.patterns)


class Definition:
    """It has a root, or rules, and the other one is None."""
    __slots__ = ('name', 'parameters', 'sites', 'root', 'rules')


class Start:
    """The checked document. `choices` maps a declared name to its count, or to None if it is declared more
    than once. Sites and patterns carry that count too, and None also for a name that is not declared."""
    __slots__ = ('batch', 'start', 'context', 'profile', 'schedule', 'pool', 'admissions', 'offered', 'grant',
                 'declarations', 'choices', 'definitions', 'entry', 'selection', 'builtin_pool')


def read(document):
    """The resolved start, or DocumentError, or OtherEdition."""
    given = read_text(document)
    profile = given
    for name in ('context', 'descriptors', 'profile'):
        need(type(profile) is dict and name in profile, 'the document has no context.descriptors.profile')
        profile = profile[name]
    need_string(profile, 'the profile')
    if profile not in PROFILES:
        raise OtherEdition(profile)
    need_members(given, ('batch', 'start', 'context', 'pool', 'admissions', 'offered', 'grant', 'declarations', 'program', 'selection', 'builtin_pool'), 'the document')
    start = Start()
    start.profile = profile
    start.batch, start.start = given['batch'], given['start']
    need_string(start.batch, 'batch')
    need_string(start.start, 'start')
    read_context(start, given['context'])
    read_pool(start, given['pool'])
    read_offer(start, given)
    read_declarations(start, given['declarations'])
    read_program(start, given['program'])
    read_schedule(start, start.context['schedule'])
    return start


def read_context(start, context):
    need_members(context, ('admission', 'admission_map', 'build', 'descriptors', 'export', 'program', 'schedule', 'scope'), 'context')
    need_members(context['descriptors'], ('canonical', 'hash', 'profile'), 'descriptors')
    for name in ('admission', 'admission_map', 'build', 'program'):
        need_string(context[name], 'context.' + name)
    for name in ('canonical', 'hash'):
        need_string(context['descriptors'][name], 'descriptors.' + name)
    need(context['export'] == 'b', 'the export is not b')
    need(context['scope'] == 'serial-root', 'the scope is not serial-root')
    start.context = context


def read_offer(start, given):
    admissions, offered, grant, selection, reserved = (given[name] for name in ('admissions', 'offered', 'grant', 'selection', 'builtin_pool'))
    need(type(admissions) is dict, 'admissions is not an object')
    for label in admissions.values():
        need(type(label) is str and label in start.pool, 'a handle is mapped to a label that is not in the pool')
    need_strings(offered, 'offered')
    need(len(offered) == 1, 'there is not exactly one offered handle')
    need_members(grant, (), 'grant', optional=('W', 'C'))
    need(all(is_natural(amount) for amount in grant.values()), 'an amount of the grant is not a natural')
    need(is_place(selection), 'selection is not [definition, occurrence, visit]')
    need_strings(reserved, 'builtin_pool')
    need(all(label in start.pool for label in reserved), 'builtin_pool has a label that is not in the pool')
    start.admissions, start.offered, start.grant, start.selection, start.builtin_pool = admissions, offered, grant, selection, reserved


# The catalogue. EDITION.md, E3-a, "Use a pool map from unique labels ..."

def read_pool(start, pool):
    """`start.pool` maps a label to ('natural', n), ('tuple', labels) or ('case', name, count, number, label)."""
    need(type(pool) is dict, 'pool is not an object')
    start.pool = {label: read_entry(label, entry) for label, entry in pool.items()}
    for label, entry in start.pool.items():
        need(all(child in start.pool for child in children(entry)), 'the pool entry %s names a label that is not in the pool' % label)
    numbers, contents = {}, set()       # equal contents would get equal numbers, so names of children need no look inside
    for label in children_first(start.pool, start.pool):
        entry = start.pool[label]
        content = entry[:-1] + (tuple(numbers[child] for child in children(entry)),) if children(entry) else entry
        need(content not in contents, 'two labels of the pool hold the same value')
        contents.add(content)
        numbers[label] = len(numbers)


def read_entry(label, entry):
    where = 'the pool entry %s' % label
    if is_natural(entry):
        return 'natural', entry
    need(type(entry) is list and entry, '%s is neither a numeral nor a list' % where)
    if entry[0] == 'natural':
        need(len(entry) == 3 and is_natural(entry[1]) and type(entry[2]) is str, '%s is not ["natural",w,s]' % where)
        width, digits = entry[1:]
        need(width > 0 and len(digits) == width and set(digits) <= {'0', '1'}, '%s has not exactly w binary digits' % where)
        need(digits[-1] == '1' or digits == '0', '%s has a zero as its highest digit' % where)
        return 'natural', int(digits[::-1], 2)
    if entry[0] == 'tuple':
        need(len(entry) == 2, '%s is not ["tuple",[...]]' % where)
        need_strings(entry[1], where)
        return 'tuple', tuple(entry[1])
    need(entry[0] == 'case' and len(entry) == 5 and type(entry[1]) is type(entry[4]) is str and is_natural(entry[2]) and is_natural(entry[3]), '%s is not of a known form' % where)
    return tuple(entry)


def children(entry):
    return entry[1] if entry[0] == 'tuple' else entry[4:] if entry[0] == 'case' else ()


def children_first(pool, roots):
    """Every label that the roots lead to, once, and after the labels that its entry names."""
    finished, begun = {}, set()
    waiting = [(label, False) for label in roots]
    while waiting:
        label, complete = waiting.pop()
        if complete:
            finished[label] = True
        elif label not in begun:
            begun.add(label)
            waiting.append((label, True))
            for child in children(pool[label]):
                need(child not in begun or child in finished, 'the pool has a cycle')
                waiting.append((child, False))
    return list(finished)


# Choices

def read_declarations(start, declarations):
    """An object, or a list of pairs, which alone can name a choice twice. The written order counts for reports."""
    if type(declarations) is dict:
        declarations = [[name, count] for name, count in declarations.items()]
    need(type(declarations) is list, 'declarations is neither an object nor a list')
    for pair in declarations:
        need(type(pair) is list and len(pair) == 2 and type(pair[0]) is str and is_natural(pair[1]), 'a declaration is not [name, count]')
        need(not set(pair[0]) & set(MARKS), 'a declared choice name has one of the marks . ( ) , ⟨ ⟩')
    start.declarations = declarations
    start.choices = dict(BUILT_IN_CHOICES)
    for name, count in declarations:
        start.choices[name] = None if name in start.choices else count


# The program. EDITION.md, E3-a, "Definitions give parameters, sites and either root or ordered rules ..."

def read_program(start, program):
    need_members(program, ('entry', 'definitions'), 'program')
    need_string(program['entry'], 'program.entry')
    need(type(program['definitions']) is dict, 'definitions is not an object')
    start.definitions = {}
    for name, written in program['definitions'].items():
        need_name(name, 'a definition')
        start.definitions[name] = read_definition(start, name, written)
    start.entry = start.definitions.get(program['entry'])
    need(start.entry, 'the entry is not a definition of the program')
    need(len(start.entry.parameters) == 1 and start.entry.root, 'the entry has not one parameter and a root')
    for definition in start.definitions.values():
        for site in definition.sites.values():
            resolve(start, site)
        check_tree(definition)


def read_definition(start, name, written):
    where = 'the definition %s' % name
    need_members(written, ('parameters', 'sites'), where, optional=('root', 'rules'))
    need(('root' in written) != ('rules' in written), '%s has not exactly one of root and rules' % where)
    definition = Definition()
    definition.name, definition.parameters = name, written['parameters']
    need_strings(definition.parameters, 'the parameters of ' + name)
    need(len(set(definition.parameters)) == len(definition.parameters), '%s names a parameter twice' % where)
    need(type(written['sites']) is dict, 'the sites of %s are not an object' % name)
    for each in definition.parameters + list(written['sites']):
        need_name(each, where)
        need(each != 'entry', '%s uses the reserved name entry' % where)
    for parameter in definition.parameters:     # both would be written definition.name
        need(parameter not in written['sites'], '%s has a parameter with the name of a site' % where)
    definition.sites = {occurrence: Site(name, occurrence) for occurrence in written['sites']}
    for occurrence, expression in written['sites'].items():
        read_expression(definition, definition.sites[occurrence], expression)
    definition.root = definition.rules = None
    if 'root' in written:
        definition.root = site_named(definition, written['root'])
    else:
        need(type(written['rules']) is list, 'the rules of %s are not a list' % name)
        definition.rules = [read_rule(start, definition, rule) for rule in written['rules']]
    return definition


def site_named(definition, occurrence):
    need(type(occurrence) is str and occurrence in definition.sites, 'the definition %s names a site that it does not have' % definition.name)
    return definition.sites[occurrence]


def read_rule(start, definition, written):
    need_members(written, ('patterns', 'body'), 'a rule of ' + definition.name)
    need(type(written['patterns']) is list, 'the patterns of a rule of %s are not a list' % definition.name)
    return Rule([read_pattern(start, pattern) for pattern in written['patterns']], site_named(definition, written['body']))


def read_pattern(start, written):
    constructors = []
    while type(written) is list and len(written) == 4 and written[0] == 'con':
        _, choice, number, inner = written
        need(type(choice) is str and is_natural(number) and type(inner) is list and len(inner) <= 1, 'a constructor pattern is not ["con",name,j,children] with at most one child')
        constructors.append((choice, start.choices.get(choice), number))
        if not inner:
            return Pattern(constructors, None)
        written = inner[0]
    need(type(written) is list and len(written) == 2 and written[0] == 'var', 'a pattern is of no known form')
    need_name(written[1], 'a pattern variable')
    return Pattern(constructors, written[1])


def read_expression(definition, site, written):
    """The forms of EDITION.md, E3-a: which sites, names and numbers each holds."""
    unknown = 'the site %s is of no form that this edition has' % site.name
    need(type(written) is list and written and type(written[0]) is str, unknown)
    form, rest = written[0], written[1:]

    def is_shaped(*types):
        return len(rest) == len(types) and all(type(each) is wanted for each, wanted in zip(rest, types))
    parts = ()
    if form == 'local' and is_shaped(str):
        site.binder = rest[0]
    elif form == 'literal' and is_shaped(str):
        site.label = rest[0]
    elif form == 'let' and is_shaped(str, str):
        parts = rest
    elif form == 'call' and is_shaped(str, list):
        site.target, parts = rest
    elif form == 'tuple' and is_shaped(list):
        parts = rest[0]
    elif form == 'case' and is_shaped(str, int, str):
        site.choice, site.number, parts = rest[0], rest[1], rest[2:]
    elif form == 'case_of' and len(rest) == 4 and type(rest[1]) is str and type(rest[2]) is list:
        site.choice = rest[1]
        for branch in rest[2]:
            need(type(branch) is list and len(branch) == 2 and is_natural(branch[0]), 'a branch of %s is not [j, body]' % site.name)
        parts = [rest[0]] + [body for _, body in rest[2]] + ([] if rest[3] is None else [rest[3]])
    elif form == 'prim' and is_shaped(str, list) and rest[0] in PRIMITIVES and len(rest[1]) == 2:
        form, parts = rest
    elif form == 'length' and is_shaped(str) or form == 'get' and is_shaped(str, str):
        parts = rest
    else:
        raise DocumentError(unknown)
    site.form = form
    site.parts = [site_named(definition, part) for part in parts]
    if form == 'case_of':
        site.branches = [(number, body) for (number, _), body in zip(rest[2], site.parts[1:])]
        site.otherwise = None if rest[3] is None else site.parts[-1]


def resolve(start, site):
    if site.form == 'literal':
        need(site.label in start.pool, 'the literal %s names a label that is not in the pool' % site.name)
    elif site.form == 'call':
        target = start.definitions.get(site.target)
        need(target, 'the call %s names no definition' % site.name)
        need(len(site.parts) == len(target.parameters) > 0, 'the call %s has not one argument for each parameter, or none' % site.name)
        site.target = target
    elif site.form in ('case', 'case_of'):
        site.count = start.choices.get(site.choice)


def check_tree(definition):
    """Every site lies on exactly one path from the root or from a rule's body, and every local names
    exactly one binder in scope. Only the two operands of one primitive may be the same site.

    A binder is written in two or three parts, and two different binders can be written alike
    (PROGRAM-INPUT.md, "Words"). So a local is resolved to the binder's kind and parts:
    ('parameter', x), ('let', site), ('branch', site, position) or ('variable', rule, x)."""
    if definition.rules is None:
        roots = [(definition.root, {'%s.%s' % (definition.name, x): ('parameter', x) for x in definition.parameters})]
    else:
        roots = [(rule.body, {'%s.r%d.%s' % (definition.name, at, p.variable): ('variable', at, p.variable) for p in rule.patterns if p.variable is not None})
                 for at, rule in enumerate(definition.rules)]
    seen = set()
    for root, bound in roots:
        in_scope = {written: [binder] for written, binder in bound.items()}
        waiting = [(root, None)]
        while waiting:
            site, binding = waiting.pop()
            if site is None:                        # the scope of a let or of a branch ends
                in_scope[binding].pop()
                continue
            if binding:
                written, binder = binding
                in_scope.setdefault(written, []).append(binder)
                waiting.append((None, written))
            need(site not in seen, 'the site %s lies on two paths' % site.name)
            seen.add(site)
            if site.form == 'local':
                binders = in_scope.get(site.binder, ())
                need(len(binders) == 1, 'the local %s does not name exactly one binder in scope' % site.name)
                site.binder = binders[0]
            waiting.extend(inner_scopes(site))
    need(len(seen) == len(definition.sites), 'the definition %s has a site on no path from its root or a rule' % definition.name)


def inner_scopes(site):
    """The parts of a site, each with the binding that its scope adds, or None."""
    if site.form == 'let':
        return [(site.parts[0], None), (site.parts[1], (site.name, ('let', site.name)))]
    if site.form == 'case_of':
        arms = [(body, ('%s.b%d' % (site.name, at), ('branch', site.name, at))) for at, (_, body) in enumerate(site.branches)]
        return [(site.parts[0], None)] + arms + ([] if site.otherwise is None else [(site.otherwise, None)])
    if site.form in PRIMITIVES and site.parts[0] is site.parts[1]:
        return [(site.parts[0], None)]
    return [(part, None) for part in site.parts]


# The schedule. EDITION.md, E3-e, "In context.schedule use the string ..."

def read_schedule(start, schedule):
    start.schedule = None
    if schedule == NOT_INTERRUPTED:
        return
    need_members(schedule, ('selection', 'after', 'cause'), 'the schedule')
    need(type(schedule['cause']) is str, 'the cause of the interruption is not a string')
    need(schedule['after'] in BOUNDARIES, 'the interruption is at no known boundary')
    need(is_place(schedule['selection']) and schedule['selection'][2] > 0, 'the interruption names no [definition, occurrence, visit] with a positive visit')
    name, occurrence, _ = schedule['selection']
    definition = start.definitions.get(name)
    site = definition.sites.get(occurrence) if definition else None
    is_entry = definition is start.entry and occurrence == 'entry'
    need(is_entry or site and site.form not in STRUCTURAL, 'the interruption names no site with an event')
    start.schedule = schedule
