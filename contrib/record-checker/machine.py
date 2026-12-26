"""The run of an admitted start, line by line.

At every point exactly one next line is right (EDITION.md, E3-c to E3-e). So this follows the run from
the document and gives the lines that the rules ask for. It never sees the given record.

What is kept, and why:
  - what waits: one frame for each unfinished call, operand list, initializer and subject. A call in
    tail position leaves no frame, and a call that has ended leaves nothing.
  - the bindings of those activations that a frame or the current step still needs, with their values
  - the visits: one number for each site that was reached
  - the names (names.py)
No line and no event is kept.

One rule needs no record of its own: that every argument of every call takes a payment that no other
argument in the whole run has taken (EDITION.md, E3-c, "prevent reuse across the run"). Each Commit
gives its payment to the one value that it delivers, and that value goes to one waiting place. A call
takes the payments of its arguments at its quote, and what its body returns has the payment of the call
instead. A let passes on the payment of its body, an analysis that of the chosen body, or that of its
subject if it answers none itself. So no payment is ever in two places, and none comes back after its use.
"""
import evidence
import structure
from document import PRIMITIVES, Site
from events import Account, Event
from matching import try_head
from names import FORMATIONS, NAMINGS, Catalogue
from prices import measured, quote, result, unit
from projection import projection


class Obtained:
    """A value on its way to the place that waits for it. `payment` is the paid event that supplies it.
    `origin` is None, or the structural origin of a bare none: the analysis that answered it."""
    __slots__ = ('value', 'payment', 'origin')

    def __init__(self, value, payment, origin=None):
        self.value, self.payment, self.origin = value, payment, origin


class Activation:
    """One invocation. `bindings` maps a binder to its value and to what a read of it shows as source."""
    __slots__ = ('number', 'bindings')

    def __init__(self, number):
        self.number, self.bindings = number, {}


# What waits for a value

class Operands:
    """An operation whose operands are being evaluated. `shown` is its frame in the pending list of its
    kind: calls, formations, and primitives with length and get (EDITION.md, E3-e; GAPS.md, A10)."""
    __slots__ = ('site', 'activation', 'obtained', 'shown')

    def __init__(self, site, activation):
        self.site, self.activation, self.obtained = site, activation, []
        self.shown = {**evidence.place(site), 'activation': activation.number, 'position': 1, 'child': site.parts[0].occurrence, 'completed': []}
        if site.form == 'call':
            self.shown['target'] = site.target.name
        else:
            self.shown['event'] = site.form
        if site.form in ('tuple', 'case'):
            self.shown['contribution_reads'] = []

    def receive(self, obtained):
        """The next operand has returned. A field or a payload is read now, all others at the quote."""
        self.obtained.append(obtained)
        position = len(self.obtained)
        self.shown['completed'].append(self.operand(position, obtained))
        if 'contribution_reads' in self.shown:
            self.shown['contribution_reads'].append(evidence.contribution_read(position, obtained.value))
        if position < len(self.site.parts):
            self.shown.update(position=position + 1, child=self.site.parts[position].occurrence)

    def operand(self, position, obtained):
        shown = {'position': position, 'reference': obtained.value.name}
        shown.update({'origin': obtained.origin} if obtained.origin else {'paid_event': obtained.payment})
        if self.site.form != 'call':
            shown['site'] = evidence.place(self.site.parts[position - 1])
        return shown


class Initializer:
    __slots__ = ('site', 'activation')

    def __init__(self, site, activation):
        self.site, self.activation = site, activation


class Subject:
    """An analysis that is entered and has not selected. `shown` are the members that its lines share."""
    __slots__ = ('site', 'activation', 'shown')

    def __init__(self, site, activation, shown):
        self.site, self.activation, self.shown = site, activation, shown


class Return:
    """The caller of a running body. What the body returns is supplied by the payment of the call."""
    __slots__ = ('payment',)

    def __init__(self, payment):
        self.payment = payment


PENDING = {'call': 'pending_arguments', 'tuple': 'pending_construction', 'case': 'pending_construction',
           **dict.fromkeys(PRIMITIVES + ('length', 'get'), 'pending_primitives')}


class Machine:
    def __init__(self, start, observer, names):
        self.start, self.observer = start, observer
        self.catalogue = Catalogue(start)
        self.naming = NAMINGS[names](self.catalogue)
        self.account = Account(start.grant)
        self.activations = 0
        self.visits, self.analysis_visits = {}, {}
        self.waiting = []
        self.pending = {name: [] for name in PENDING.values()}
        self.site = self.activation = None      # to be evaluated next, or
        self.delivered = None                   # the value that has just been obtained
        self.sample = None
        self.ending = None

    def private_lines(self):
        """All lines but the last."""
        yield from self.enter()
        while self.ending is None:
            if self.delivered is None:
                yield from self.evaluate(self.site, self.activation)
            elif self.waiting:
                obtained, self.delivered = self.delivered, None
                yield from self.deliver(obtained)
            else:
                self.ending = ('result', self.delivered.value)

    def last_line(self, size):
        sample = None
        if self.observer == 'linked-exact':     # zero and what is left, if the selected event was never paid
            sample = self.sample or ([0, 0], self.account.available)
        return projection(self.observer, self.ending, sample, size)

    # Evaluation. The value of a let or an analysis is that of its body, so neither leaves a frame behind.

    def go_to(self, site, activation):
        self.site, self.activation, self.delivered = site, activation, None

    def evaluate(self, site, activation):
        if site.form == 'let':
            self.waiting.append(Initializer(site, activation))
            self.go_to(site.parts[0], activation)
        elif site.form == 'case_of':
            yield self.enter_analysis(site, activation)
        elif site.parts:
            frame = Operands(site, activation)
            self.waiting.append(frame)
            self.pending[PENDING[site.form]].append(frame.shown)
            self.go_to(site.parts[0], activation)
        else:
            yield from self.reach(site, activation)

    def deliver(self, obtained):
        frame = self.waiting[-1]
        if type(frame) is Operands:
            frame.receive(obtained)
            if len(frame.obtained) < len(frame.site.parts):
                self.go_to(frame.site.parts[len(frame.obtained)], frame.activation)
                return
            self.waiting.pop()
            self.pending[PENDING[frame.site.form]].pop()     # closed before the quote (GAPS.md, B2)
            yield from self.reach(frame.site, frame.activation, frame.obtained, frame.shown['completed'])
            return
        self.waiting.pop()
        if type(frame) is Initializer:
            yield self.extend(frame.site, frame.activation, obtained)
        elif type(frame) is Subject:
            yield self.select(frame, obtained)
        else:       # the payment of the call supplies the value, also for a bare none (GAPS.md, B1)
            self.delivered = Obtained(obtained.value, frame.payment)

    # Lets and analyses. EDITION.md, E3-c, "Enter analysis once per reach ..."

    def extend(self, site, activation, obtained):
        binding = structure.let_binding(site, activation.number, self.account.commits, obtained)
        activation.bindings['let', site.name] = obtained.value, binding
        self.go_to(site.parts[1], activation)
        members = {name: member for name, member in binding.items() if name != 'activation'}
        return structure.line('let-extension', site, activation.number, self.account, **members)

    def enter_analysis(self, site, activation):
        """The visit counts at once, before the subject."""
        visit = self.analysis_visits[site] = self.analysis_visits.get(site, 0) + 1
        frame = Subject(site, activation, structure.analysis_members(site, visit, self.account.commits))
        self.waiting.append(frame)
        self.go_to(site.parts[0], activation)
        return structure.line('analysis-enter', site, activation.number, self.account, **frame.shown)

    def select(self, frame, obtained):
        """A case of the same choice takes its branch or the else. Everything else answers the admitted
        none, which nobody pays for: the payment stays that of the subject, and the origin is structural."""
        site, activation, value = frame.site, frame.activation, obtained.value
        visit = frame.shown['visit']
        if value.kind != 'case' or (value.choice, value.count) != (site.choice, site.count):
            none = self.catalogue.none
            origin = {**evidence.place(site), 'origin': 'Q-CaseNone', 'visit': visit, 'activation': activation.number}
            self.delivered = Obtained(none, obtained.payment, origin)
            selection = {'kind': 'Q-CaseNone', 'reference': none.name}
        else:
            position = next((at for at, (number, _) in enumerate(site.branches) if number == value.number), None)
            if position is None:
                body = site.otherwise
                selection = {'kind': 'else', 'body': evidence.place(body)}
            else:
                body = site.branches[position][1]
                binding = structure.branch_binding(site, activation.number, self.account.commits, visit, position, obtained)
                activation.bindings['branch', site.name, position] = value.payload, binding
                selection = {'kind': 'branch', 'position': position, 'body': evidence.place(body), 'binding': binding}
            self.go_to(body, activation)
        return structure.selected(site, activation.number, self.account, frame.shown, obtained, selection)

    # Events

    def enter(self):
        """The first event. Its Commit binds the input and makes activation 1 (EDITION.md, E3-b, top.entry)."""
        definition = self.start.entry
        handle = self.start.offered[0]
        value = self.catalogue.values[self.start.admissions[handle]]
        event = Event('entry', Site(definition.name, 'entry'), 1, None)
        event.source = {'handle': handle, 'binder': '%s.%s' % (definition.name, definition.parameters[0]), 'reference': value.name}
        if self.fund(event, unit('top.entry'), {}):
            activation, stage = self.new_activation(definition, [value])
            self.pay(event, stage, activation.number)
            self.go_to(definition.root, activation)
        yield from self.write(event)

    def reach(self, site, activation, operands=(), completed=()):
        """The operands have returned, so the site is reached. That counts as a visit also if it then stops."""
        visit = self.visits[site] = self.visits.get(site, 0) + 1
        event = Event(site.form, site, visit, activation.number)
        if site.form == 'local':
            value, event.source = activation.bindings[site.binder]
            yield from self.read(event, value)
        elif site.form == 'literal':
            value = self.catalogue.values[site.label]
            event.source = {'literal': site.label, 'reference': value.name}
            yield from self.read(event, value)
        elif site.form == 'call':
            target = site.target
            event.source = {'target': target.name, 'child_sites': [part.occurrence for part in site.parts], 'formals': ['%s.%s' % (target.name, x) for x in target.parameters]}
            yield from self.call(event, site, activation, operands)
        else:
            event.source = {'operands': completed}
            if site.form == 'case':
                event.source.update(choice=site.choice, count=site.count, alternative=site.number)
            yield from self.operate(event, site, [operand.value for operand in operands])

    def read(self, event, value):
        if self.fund(event, unit('read'), {}):
            self.delivered = Obtained(value, self.pay(event, {'reference': value.name}, event.activation))
        yield from self.write(event)

    def operate(self, event, site, values):
        price = quote(site.form, values)
        is_primitive = site.form in PRIMITIVES
        if site.form in ('tuple', 'case'):
            shown = {'arity': len(values), 'contribution_reads': [evidence.contribution_read(at, value) for at, value in enumerate(values, 1)]}
        else:
            shown = {'operand_headers': evidence.operand_headers(site.form, values), **(evidence.price(site.form, price) if is_primitive else {})}
        made = None
        if self.fund(event, price, shown, values):
            if price.row in ('get.inside', 'get.outside'):
                event.fragments.append(evidence.position_check(values))
            made = result(price.row, site, values, self.catalogue)
            naming = self.naming.name(made) if price.row in FORMATIONS else {}
            stage = {**evidence.staged(price, values, made, self.catalogue), **naming}
            self.delivered = Obtained(made, self.pay(event, stage, event.activation))
        if is_primitive and event.fragments:        # not at a stop before the quote
            event.extra['primitive'] = evidence.primitive(price, made, event.is_funded)
        yield from self.write(event)

    def call(self, event, site, activation, arguments):
        """Paid like every call, also if it jumps. The heads of rules are tried after the payment."""
        ready = structure.ready_arguments(arguments)
        inner = None
        if self.fund(event, unit('call.ordinary'), {'prepayment': ready}):
            inner, stage = self.new_activation(site.target, [argument.value for argument in arguments])
            payment = self.pay(event, stage, event.activation)
            if not (self.waiting and type(self.waiting[-1]) is Return):     # else that caller's payment counts anyway
                self.waiting.append(Return(payment))
        if site.target.rules is None:
            if inner:
                self.go_to(site.target.root, inner)
            yield from self.write(event)
            return
        ruled = {'visit': event.visit, 'target': site.target.name, 'ready_arguments': ready}
        if event.stop and 'axis' in event.stop:
            unreached = structure.line('rule-selection', site, event.activation, self.account, **ruled, phase='WorkCheck', selection='unreached')
            yield from self.write(event, [unreached])
        else:
            yield from self.write(event)
        if not event.stop:
            yield self.choose_rule(site, event.activation, inner, arguments, ruled)

    def choose_rule(self, site, caller, inner, arguments, ruled):
        """EDITION.md, E3-c, "Try ordered complete heads from zero each activation"."""
        definition, prefix = site.target, self.account.commits
        ruled = {**ruled, 'phase': 'RuleSelection', 'callee_activation': inner.number, 'call_commit_ordinal': prefix, 'rejected': []}
        for at, rule in enumerate(definition.rules):
            trial = try_head(rule, [argument.value for argument in arguments])
            bindings = [structure.variable_binding(definition, at, inner.number, prefix, binding, arguments) for binding in trial.bindings]
            if not trial.failure:
                for (_, _, variable, value), binding in zip(trial.bindings, bindings):
                    inner.bindings['variable', at, variable] = value, binding
                self.go_to(rule.body, inner)
                selected = {'rule': at, 'body': evidence.place(rule.body), 'accesses': structure.pattern_reads(trial), 'substitution': bindings}
                return structure.line('rule-selection', site, caller, self.account, **ruled, selection='matched', selected=selected)
            ruled['rejected'].append(structure.rejection(at, trial, bindings))
        values = [argument.value for argument in arguments]
        self.ending = ('failure', definition, values)
        failure = {'definition': definition.name, 'argument_references': [value.name for value in values], 'held': []}
        return structure.line('rule-selection', site, caller, self.account, **ruled, selection='unmatched', failure=failure)

    # The steps that all events share

    def fund(self, event, price, shown, values=()):
        """From the quote to the full hold. False if the run ends before that, or under the hold."""
        scope = self.start.context['scope']
        if self.interrupts(event, 'before-quote'):
            return False
        event.quote(price, shown)
        bound_to = {'profile': self.start.profile, 'operands': [value.name for value in values], 'visit': event.visit, **event.place}
        if event.is_refused(price, self.account, scope, bound_to):
            return False
        if price.check == 'sizing' and event.is_too_large(price, self.account, values, measured(price.row, values), scope):
            return False
        event.hold(self.account)
        return not self.interrupts(event, 'hold')

    def pay(self, event, stage, activation):
        payment = event.commit(self.account, stage, activation)
        if self.is_place(self.start.selection, event):
            self.sample = (event.debit, self.account.available)
        self.interrupts(event, 'commit')
        return payment

    def interrupts(self, event, boundary):
        schedule = self.start.schedule
        if not schedule or schedule['after'] != boundary or not self.is_place(schedule['selection'], event):
            return False
        event.interrupt(schedule, self.account)
        return True

    @staticmethod
    def is_place(selection, event):
        return selection == [event.place['definition'], event.place['occurrence'], event.visit]

    def new_activation(self, definition, values):
        """The bindings of a call or of the entry, staged for the Commit that comes next."""
        self.activations += 1
        activation = Activation(self.activations)
        shown = []
        for parameter, value in zip(definition.parameters, values):
            binding = {'binder': '%s.%s' % (definition.name, parameter), 'bound_by_commit': self.account.commits + 1, 'reference': value.name}
            activation.bindings['parameter', parameter] = value, binding
            shown.append(binding)
        return activation, {'activation': activation.number, 'definition': definition.name, 'bindings': shown}

    def write(self, event, unreached=()):
        """The line of the event, and after a stop the lines that close the open analyses, innermost first
        (EDITION.md, E3-c, "Real cuts close pending subjects inside out"). A failure closes none."""
        pending = {name: frames for name, frames in self.pending.items() if frames or name == 'pending_arguments'}
        yield event.line(self.account, pending)
        if event.stop:
            yield from unreached
            for frame in reversed(self.waiting):
                if type(frame) is Subject:
                    yield structure.line('analysis-subject-cut', frame.site, frame.activation.number, self.account, **frame.shown, stop=event.stop)
            self.ending = ('stop', event.stop)
