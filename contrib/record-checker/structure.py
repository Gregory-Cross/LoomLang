"""The lines between the events: let-extension, the three of an analysis, and rule-selection.

EDITION.md, E3-e, "Members of the lines between the events", with its table. The parts of `binding`,
`substitution`, `ready_arguments`, `accesses` and the headers follow what the reference prints (GAPS.md, A7, A16, B4).
"""
from evidence import header, place


def line(transition, site, activation, account, **members):
    """The members that all these lines have. The balances and the prefix are those of the moment."""
    return {'kind': 'private-structure', 'transition': transition, **place(site), 'activation': activation,
            'available': account.available, 'committed_prefix': account.commits, **members}


def supplied(name, obtained):
    """Who supplies a value: `name_paid_event`, or for a bare none its structural origin alone (EDITION.md, E3-a)."""
    return {name + '_origin': obtained.origin} if obtained.origin else {name + '_paid_event': obtained.payment}


# What a binding shows. The same object stands in the line that makes it and in each read of the binder.

def let_binding(site, activation, prefix, obtained):
    return {'binder': site.name, 'activation': activation, 'let_site': place(site), 'bound_at_prefix': prefix, 'reference': obtained.value.name, **supplied('initializer', obtained)}


def branch_binding(site, activation, prefix, visit, position, obtained):
    return {'binder': '%s.b%d' % (site.name, position), 'activation': activation, 'analysis_site': place(site), 'analysis_visit': visit, 'branch_position': position,
            'bound_at_prefix': prefix, 'reference': obtained.value.payload.name, 'subject_reference': obtained.value.name, 'subject_origin': obtained.origin or obtained.payment}


def variable_binding(definition, rule, activation, prefix, binding, arguments):
    """A bare none as argument keeps its origin beside its payment (EDITION.md, E3-e, "A variable that is bound ...")."""
    position, depth, variable, value = binding
    argument = arguments[position - 1]
    shown = {'binder': '%s.r%d.%s' % (definition.name, rule, variable), 'activation': activation, 'rule': rule, 'parameter_position': position, 'payload_depth': depth,
             'bound_at_prefix': prefix, 'reference': value.name, 'argument_reference': argument.value.name, 'argument_paid_event': argument.payment}
    if argument.origin:
        shown['argument_origin'] = argument.origin
    return shown


# Analyses

def analysis_members(site, visit, prefix):
    """The four members that enter, select and subject-cut share."""
    return {'visit': visit, 'choice': [site.choice, site.count], 'subject_site': place(site.parts[0]), 'subject_prefix_before': prefix}


def selected(site, activation, account, analysis, obtained, selection):
    """One read of the subject's header, and one of its slot if a branch is taken."""
    subject = obtained.value
    accesses = [{'access': 'subject-header', 'phase': 'AnalysisSelection', 'reference': subject.name}]
    if selection['kind'] == 'branch':
        accesses.append({'access': 'payload-reference', 'phase': 'AnalysisSelection', 'reference': subject.name, 'obtained_reference': subject.payload.name})
    return line('analysis-select', site, activation, account, **analysis, accesses=accesses, selection=selection,
                subject_header=header(subject), subject_origin=obtained.origin or obtained.payment, subject_reference=subject.name)


# Rules

def ready_arguments(arguments):
    """From the quote of a call on, the payment stands beside the origin of a bare none (EDITION.md, E3-a, "Four places ...")."""
    shown = []
    for position, argument in enumerate(arguments, 1):
        shown.append({'position': position, 'reference': argument.value.name, 'paid_event': argument.payment})
        if argument.origin:
            shown[-1]['origin'] = argument.origin
    return shown


def pattern_reads(pattern_trial):
    """Each read of a head: the header of a value, or the slot of a case."""
    shown = []
    for position, depth, read, value in pattern_trial.reads:
        access = {'phase': 'RuleSelection', 'parameter_position': position, 'payload_depth': depth, 'reference': value.name}
        if read == 'slot':
            access.update(access='pattern-payload-reference', obtained_reference=value.payload.name)
        else:
            access.update(access=read, header=header(value))
        shown.append(access)
    return shown


def rejection(rule, trial, discarded):
    position, depth, reason, expected, observed = trial.failure
    failure = {'payload_depth': depth, 'reason': reason}
    if reason == 'different-tag':
        failure.update(expected=expected, observed=observed)
    return {'rule': rule, 'failing_position': position, 'failure': failure, 'accesses': pattern_reads(trial), 'discarded_bindings': discarded}
