"""Prove that the stop comparison notices deliberately corrupted evidence."""

import argparse
import copy
import json
from pathlib import Path

from run_stops import evaluate, check_waiting_places, serialized
from stop_replay import EvidenceMismatch, check_work_or_construction, ident, need, release_account


def refused(cases, name, fn):
    try:
        fn()
    except EvidenceMismatch as fault:
        cases[name] = str(fault)
    else:
        raise AssertionError('undetected corruption: ' + name)


def check(controls):
    offer = json.loads((controls / 'HELD-ALIAS.offer.json').read_bytes())
    f = evaluate(offer)
    need(f['phase'] == 'Return' and f['value'] == [2, 5], 'wrong funded control')
    root, inner = f['reached'][1], None
    for e in f['reached']:
        p = e.get('parent') or {}
        if p.get('site') == root['site'] and p.get('role') == 'field-later':
            inner = e
    need(inner is not None and inner['form'] == 'add', 'control not bound to exact written Add')
    i = inner['paid_prefix_after'] - 1
    key = ident(root)
    actual = check_work_or_construction(evaluate, offer, f, i, 0, needs_parent=key)
    paired = check_work_or_construction(evaluate, offer, f, i, 1, needs_parent=key)
    need(paired['terminal']['released'] == [[paired['normal_request'][0], 0]], 'control must exercise WorkHold release')
    cases = {}

    def mutate(fn, axis=0):
        def plant(offer_variant):
            change = evaluate(offer_variant)
            fn(change)
            return change
        check_work_or_construction(plant, offer, f, i, axis, needs_parent=key)

    refused(cases, 'wrong visit', lambda: mutate(lambda b: b['terminal'].update(visit=9)))
    refused(cases, 'removed earlier Commit', lambda: mutate(lambda b: b['paid'].pop(1)))
    refused(cases, 'wrong selected sample', lambda: mutate(lambda b: b['sample'][1].__setitem__(0, 0)))
    refused(cases, 'lost waiting frame', lambda: mutate(lambda b: b['terminal']['pending'].pop()))
    refused(cases, 'false measured construction on WorkCheck', lambda: mutate(
        lambda b: b['terminal']['requested'].__setitem__(1, 3)))
    refused(cases, 'wrong work deficit', lambda: mutate(lambda b: b['terminal']['deficits'].__setitem__(0, 0)))
    refused(cases, 'double refund of sizing hold', lambda: mutate(lambda b: b['terminal']['released'].append([1, 0]), 1))
    refused(cases, 'unpaid private stage', lambda: mutate(lambda b: b['terminal']['logical_steps'].append('Stage')))

    variant = copy.deepcopy(actual)
    owned = next(frame for frame in variant['terminal']['pending'] if ident(frame) == key)
    owned['obtained'].clear()
    refused(cases, 'lost earlier aliased tuple position', lambda: check_waiting_places(
        variant, ['a3a-pair', 'tuple', 'field-later', 'add'], root, 'inside-inner'))

    nested = json.loads((controls / 'CONTROL-RESULTS.json').read_bytes())['nested_subjects']['check']
    nested['cuts'].reverse()
    refused(cases, 'permuted two same-run analysis cuts', lambda: release_account(nested))
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('controls', type=Path)
    args = parser.parse_args()
    cases = check(args.controls)
    print(serialized({'all_corruptions_rejected': len(cases), 'checks': cases}), end='')
