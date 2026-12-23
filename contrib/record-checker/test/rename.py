"""Turns a record with today's names into the same record with the new names.

New rule: the k-th committed formation of a run makes ["formed",k], always. No member "interned".
No evaluator prints such records yet, so the tests make them here, without the checker's help.
Two values with one name today can have two names tomorrow. So a name alone does not say which
value is meant. The place does: the event that paid for it, the binder it is read from, or the
slot it was read out of.

back() goes the other way with nothing but a table of contents, as THEOREMS.md of the branch
claude/cloud-2026-12-22-names-theorem-in-lean describes it. back(forward(r)) must be r.
"""
import json

FORMING = ('add', 'sub', 'compare', 'length', 'tuple', 'case')
ZERO, EMPTY, NONE = ['canonical', 'natural-zero'], ['builtin', 'empty-tuple'], ['builtin', 'none']


def key(value):
    return json.dumps(value, sort_keys=True)


def of_the_document(document):
    """Contents of the values that the start brings: {name: content}, children by name.
    Every number of the pool counts, a tuple or a case only if a root leads to it."""
    start = json.loads(document)
    pool = {label: int(entry[2][::-1], 2) if type(entry) is list and entry[0] == 'natural' else entry for label, entry in start['pool'].items()}
    sites = [site for d in start['program']['definitions'].values() for site in d['sites'].values()]
    reached, open_ = set(), [start['admissions'][h] for h in start['offered']] + [s[1] for s in sites if s[0] == 'literal'] + start['builtin_pool']
    while open_:
        label = open_.pop()
        if label not in reached:
            reached.add(label)
            entry = pool[label]
            open_ += [] if isinstance(entry, int) else entry[1] if entry[0] == 'tuple' else [entry[4]]

    def name(label):
        return ZERO if pool[label] == 0 else label
    contents = {}
    for label, entry in pool.items():
        if isinstance(entry, int):
            contents[key(name(label))] = entry
        elif label not in reached:
            continue
        elif entry[0] == 'tuple':
            contents[key(label)] = ('tuple', [name(child) for child in entry[1]])
        else:
            contents[key(label)] = ('case', entry[1:4], [name(entry[4])])
    known = {key(content): json.loads(n) for n, content in contents.items()}
    empty = known.setdefault(key(('tuple', [])), EMPTY)
    contents[key(empty)] = ('tuple', [])
    none = known.setdefault(key(('case', ['option', 2, 0], [empty])), NONE)
    contents[key(none)] = ('case', ['option', 2, 0], [empty])
    return contents, none


def content_of(stage):
    """What a formation made, from the fragment that shows it."""
    if 'slots' in stage:
        header = stage['header']
        return ('tuple', stage['slots']) if header['kind'] == 'tuple' else ('case', [header['choice'], header['count'], header['alternative']], stage['slots'])
    return stage['natural'] if 'natural' in stage else stage['arity']


class Forward:
    def __init__(self, document):
        self.contents, self.none = of_the_document(document)
        self.formed = 0
        self.paid = {}      # commit ordinal of an event -> name of the value that it handed on
        self.bound = {}     # (activation, binder) -> name
        self.last = None    # name of the value handed on last: what a call returns

    def child(self, value, position):
        return self.contents[key(value)][-1][position]

    def of(self, payment, origin=None):
        """The value that a payment stands for. A call hands on what its body handed on last.
        A bare none names its origin, and as an argument also the payment that supplied it."""
        return self.none if payment is None or origin else self.paid.setdefault(payment['commit_ordinal'], self.last)

    def tree(self, value):
        """The names in the order in which a projection reads a value: [(name, name read out of its slot or None)]."""
        yield value, None
        content = self.contents[key(value)]
        if not isinstance(content, int):
            for inner in content[-1]:
                yield value, inner
                yield from self.tree(inner)

    def line(self, line):
        event, transition = line.get('event'), line.get('transition')
        positions = {}
        if event:
            for operand in line.get('source', {}).get('operands', []) + [p for f in line['fragments'] for p in f.get('prepayment', [])]:
                positions[operand['position']] = self.of(operand.get('paid_event'), operand.get('origin'))
        for argument in line.get('ready_arguments', []):
            positions[argument['position']] = self.of(argument.get('paid_event'), argument.get('origin'))
        committed = [f for f in line.get('fragments', []) if f['phase'] == 'Commit']
        result = None
        if event in FORMING and any('interned' in f for f in line['fragments']):
            result = ['formed', self.formed + 1]
        elif event == 'local':
            result = self.bound[line['activation'], line['source']['binder']]
        elif event == 'literal':
            result = line['source']['reference']
        elif event in FORMING + ('get',) and committed:
            published = committed[0]['publication']
            result = next((self.child(positions[1], a['index']) for a in published.get('accesses', []) if a['access'] == 'field-slot'), self.none)
        subject = self.of(line['subject_origin'] if 'commit_ordinal' in line['subject_origin'] else None) if 'subject_origin' in line else None
        if transition == 'let-extension':
            self.bound[line['activation'], line['binder']] = self.of(line.get('initializer_paid_event'))
        if event is None and transition is None and 'projection' in line:
            return self.projection(line)

        def value(node, positions):
            """The new name for node['reference'] by its place."""
            if 'paid_event' in node or 'origin' in node:
                return self.of(node.get('paid_event'), node.get('origin'))
            if 'argument_reference' in node:
                return self.inside(positions.get(node['parameter_position']) or self.of(node.get('argument_paid_event'), node.get('argument_origin')), node['payload_depth'])
            if 'subject_reference' in node and 'analysis_site' in node:
                return self.child(subject, 0) if transition else result
            if 'binder' in node:
                if event == 'call' or event == 'entry':
                    return positions[[b['binder'] for b in node['among']].index(node['binder']) + 1] if event == 'call' else node['reference']
                return self.bound[line['activation'], node['binder']]
            if 'parameter_position' in node:
                return self.inside(positions[node['parameter_position']], node['payload_depth'])
            if node.get('kind') == 'admitted-empty-tuple' or transition and node.get('kind') == 'Q-CaseNone':
                return node['reference']
            if 'position' in node:
                return positions[node['position']]
            return subject if transition else result

        def walk(node, positions):
            if isinstance(node, list):
                if node and isinstance(node[0], dict) and 'binder' in node[0]:
                    node = [{**item, 'among': node} for item in node]
                return [walk(item, positions) for item in node]
            if not isinstance(node, dict):
                return node
            if 'completed' in node:
                positions = {c['position']: self.of(c.get('paid_event'), c.get('origin')) for c in node['completed']}
            new = {k: walk(v, positions) for k, v in node.items() if k not in ('interned', 'among', 'reference', 'start_context')}
            if 'start_context' in node:
                new['start_context'] = node['start_context']
            if 'reference' in node:
                new['reference'] = value(node, positions)
            if 'obtained_reference' in node:
                new['obtained_reference'] = self.child(new['reference'], node.get('index', 0))
            if 'argument_reference' in node:
                new['argument_reference'] = positions.get(node['parameter_position']) or self.of(node.get('argument_paid_event'), node.get('argument_origin'))
            if 'subject_reference' in node:
                new['subject_reference'] = subject if transition else self.bound[line['activation'], node['binder'], 'subject']
            if 'slots' in node:
                new['slots'] = [positions[i + 1] for i in range(len(node['slots']))] if event != 'compare' else node['slots']
            if 'argument_references' in node:
                new['argument_references'] = [positions[i + 1] for i in range(len(node['argument_references']))]
            if 'price_row' in node and 'operands' in node:
                new['operands'] = [positions[i + 1] for i in range(len(node['operands']))]
            if node.get('phase') == 'PositionCheck' and 'index' in node:
                new['tuple'], new['index'] = positions[1], positions[2]
            return new
        new = walk(line, positions)
        self.after(line, new, event, result, committed, subject)
        return new

    def inside(self, value, depth):
        for _ in range(depth):
            value = self.child(value, 0)
        return value

    def after(self, line, new, event, result, committed, subject):
        if event and committed:
            published = next(f for f in new['fragments'] if f['phase'] == 'Commit')['publication']
            for binding in published.get('bindings', []):
                self.bound[published['activation'], binding['binder']] = binding['reference']
            self.arguments = [b['reference'] for b in published.get('bindings', [])] or getattr(self, 'arguments', [])
            if event in FORMING and 'interned' in committed[0]['publication']:
                self.formed += 1
                self.contents[key(result)] = content_of(published)
            if event not in ('call', 'entry'):
                self.last = self.paid[line['terminal']['commit']['commit_ordinal']] = result
        if line.get('transition') == 'rule-selection':
            for binding in new.get('selected', {}).get('substitution', []):
                self.bound[binding['activation'], binding['binder']] = binding['reference']
            if 'failure' in new:
                self.arguments = new['failure']['argument_references']
        if line.get('transition') == 'analysis-select':
            binding = new['selection'].get('binding')
            if binding:
                self.bound[line['activation'], binding['binder']] = binding['reference']
                self.bound[line['activation'], binding['binder'], 'subject'] = subject
            if new['selection']['kind'] == 'Q-CaseNone':
                self.last = self.none

    def projection(self, line):
        """The names in a projection follow from the value alone."""
        ended = line['projection']
        roots = self.arguments if 'failure' in ended else [self.last] if 'result' in ended else []
        names = [pair for root in roots for pair in self.tree(root)]
        accesses = line['private_projection_accesses']
        assert len(names) == len(accesses)
        return {**line, 'private_projection_accesses': [{**a, 'reference': n, **({'obtained_reference': o} if o is not None else {})} for a, (n, o) in zip(accesses, names)]}


def forward(document, lines):
    if lines[0]['kind'] == 'pre-entry':
        return lines
    names = Forward(document)
    return [names.line(line) for line in lines]


def back(document, lines):
    """Today's record from a new one: a table of contents gives each formed value its old name."""
    if lines[0]['kind'] == 'pre-entry':
        return lines
    contents, _ = of_the_document(document)
    table = {key(content): json.loads(name) for name, content in contents.items()}
    old, counter = {}, 1

    def walk(node):
        if isinstance(node, list):
            return old[node[1]] if len(node) == 2 and node[0] == 'formed' and type(node[1]) is int and node[1] in old else [walk(n) for n in node]
        return {k: walk(v) for k, v in node.items()} if isinstance(node, dict) else node
    result = []
    for line in lines:
        hit = None
        if line.get('event') in FORMING:
            made = next((f for f in line['fragments'] if f['phase'] == 'Stage' and isinstance(f['reference'], list) and f['reference'][0] == 'formed' and f['reference'][1] == len(old) + 1 and ('slots' in f or 'natural' in f or f.get('route') == 'tuple')), None)
            if made:
                content = key(content_of(walk(made)))
                hit = content in table
                if not hit:
                    table[content] = ['formed', counter]
                    counter += 1
                old[made['reference'][1]] = table[content]
        new = walk(line)
        if hit is not None:
            for fragment in new['fragments']:
                for place in (fragment, fragment.get('publication', {})):
                    if place.get('phase') == 'Stage' or place is not fragment and place:
                        place['interned'] = hit
        result.append(new)
    return result
