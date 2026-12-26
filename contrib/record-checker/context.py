"""The member start_context, the same on every line but the last. EDITION.md, E3-e, "Copy the context
with offered, selection, ..." and "In start_context use offered and selection arrays, ...".
"""
from names import CANONICAL_ZERO


def start_context(start, catalogue):
    shown = {
        **start.context, 'offered': start.offered, 'selection': start.selection, 'entry': start.entry.name, 'grant': start.grant,
        'choices': start.choices, 'admitted_input': catalogue.values[start.admissions[start.offered[0]]].name}
    if catalogue.has_zero:
        shown['canonical_zero'] = CANONICAL_ZERO
    if start.profile == 'a3b-pair':
        shown['meaning_manifest'] = meaning_manifest(start)
    return shown


def meaning_manifest(start):
    """Whether some head of a definition consists of variables only. If not, a call of it may fail."""
    coverage = {}
    for definition in start.definitions.values():
        if definition.rules is not None:
            covered = any(rule.is_unconditional() for rule in definition.rules)
            coverage[definition.name] = 'all-variable-head' if covered else 'coverage-unestablished'
    return {'head_coverage': coverage, 'possible_effects': ['unmatched-call'] if 'coverage-unestablished' in coverage.values() else []}
