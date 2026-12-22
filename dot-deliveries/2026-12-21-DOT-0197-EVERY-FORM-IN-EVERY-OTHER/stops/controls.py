"""Small explicit alias/lifetime and nested-open-subject controls for 0197."""

import argparse
import copy
from pathlib import Path

from run_stops import evaluate, find_outer_inner, make_offer, serialized
from stop_replay import (alias_summary, check_scheduled, check_work_or_construction, encoded,
                         event_selection, ident, need, release_account, sum_debit)


def save_offer(output, name, offer):
    (output / (name + '.offer.json')).write_bytes(encoded(offer))


def funded(o):
    full = evaluate(o)
    need(full['phase'] == 'Return', 'funded control failed: ' + str(full.get('detail')))
    w, c = sum_debit(full['paid'])
    o['grant'] = {'W': w, 'C': c}
    exact = evaluate(o)
    need(exact['phase'] == 'Return' and exact['available'] == [0, 0] and exact['value'] == full['value'],
         'not the same value with exact funding')
    return exact


def alias_offer():
    offer, (b,) = make_offer('a3a-pair', [('tuple', 'field-later', 'add')], start='Q0197-stop-held-alias')
    sites = offer['program']['definitions']['d']['sites']
    _, children = sites[b['outer_occurrence']]
    first, add = children
    left, right = sites[add][2]
    # No 2 or 3 is seeded. The earlier field constructs 2. Inner left constructs
    # the same content (paid hit); right makes a genuinely fresh 3 without yet
    # returning from the inner Add awaiting the outer tuple's second position.
    for root, suffix in ((first, 'former'), (left, 'copy'), ('fresh-base', 'seed')):
        symbols = ['one-' + suffix + '-first', 'one-' + suffix + '-second']
        for s in symbols:
            sites[s] = ['literal', 'one']
        sites[root] = ['prim', 'add', symbols]
    sites['fresh-plus-one'] = ['literal', 'one']
    sites[right] = ['prim', 'add', ['fresh-base', 'fresh-plus-one']]
    return offer, b


def main(output):
    output.mkdir(exist_ok=True, parents=True)
    notes = {}
    o, b = alias_offer()
    full = funded(o)
    save_offer(output, 'HELD-ALIAS', o)
    need(full['value'] == [2, 5], 'wrong independent alias control return')
    outer, inner = find_outer_inner(full, b)
    idx = inner['paid_prefix_after'] - 1
    earlier_paid = full['paid'][(full['paid'][idx]['current_operands'][0]['supplier']) - 1]
    need(earlier_paid.get('interned') is True and earlier_paid['debit'][1] > 0,
         'same logical value did not remain a fully paid hit')
    variants = {
        'inner W-1': check_work_or_construction(evaluate, o, full, idx, 0, needs_parent=ident(outer)),
        'inner C-1': check_work_or_construction(evaluate, o, full, idx, 1, needs_parent=ident(outer)),
        **{('inner at ' + stage): check_scheduled(evaluate, o, full, idx, stage, needs_parent=ident(outer))
           for stage in ('before-quote', 'hold', 'commit')},
        'outer before Quote, preserve selected inner debit': check_scheduled(
            evaluate, o, full, outer['paid_prefix_after'] - 1, 'before-quote',
            reach_selector=event_selection(full['paid'][idx])),
    }
    for label, run in variants.items():
        release_account(run)
        if not label.startswith('inner'):
            continue
        aliases = alias_summary(run, outer, inner)
        need(set(aliases['shared_pending_outer_and_inner_names']) == {'["formed",1]'},
             'expected same formed 2 in two distinct held positions')
        shared = aliases['shared_pending_outer_and_inner_names']['["formed",1]']
        need(shared[0][0][3] != shared[1][0][3], 'two slots silently collapsed to one producer')
        need(set(aliases['formed_names_only_in_inner_operand_frames']) == {'["formed",2]'},
             'fresh 3 absent or was also held by an outside lexical/operand position')
        run['aliases'] = aliases
    notes['held_alias'] = {'funded_return': full['value'], 'checks': variants, 'base': 'HELD-ALIAS.offer.json'}

    pair = ('analysis', 'subject', 'analysis')
    p, bs = make_offer('a3b-pair', [('analysis', 'arm', 'literal'), pair], start='Q0197-stop-nested-subjects')
    pf = funded(p)
    outer, inner = find_outer_inner(pf, bs[1])
    start = inner['paid_prefix_before']
    need(any(e.get('kind') == 'analysis-select' and e['site'] == bs[0]['outer_site'] for e in pf['structural']),
         'closed-subject decoy was not selected')
    nested = check_work_or_construction(evaluate, p, pf, start, 0, needs_parent=ident(outer))
    order = release_account(nested)['analysis_subject_cut_sequence']
    need(order == [list(ident(inner)), list(ident(outer))], 'double subject cut wrong or closed decoy re-cut')
    save_offer(output, 'NESTED-SUBJECTS', p)
    notes['nested_subjects'] = {'base': 'NESTED-SUBJECTS.offer.json', 'closed': bs[0]['outer_site'], 'order': order,
                                'check': nested}

    r, (rb,) = make_offer('a3b-pair', [('call-ruled', 'arg-later', 'call-plain')], start='Q0197-stop-ruled-suppliers')
    rf = funded(r)
    outer, inner = find_outer_inner(rf, rb)
    inner_idx = inner['paid_prefix_after'] - 1
    at_outer = next(j for j, e in enumerate(rf['paid']) if ident(e) == ident(outer))
    rw = check_work_or_construction(evaluate, r, rf, inner_idx, 0, needs_parent=ident(outer))
    ralias = alias_summary(rw, outer, inner)['shared_outer_position_and_inner_callee_binding_names']
    need(bool(ralias), 'ruled wait did not preserve earlier equal reference separately from callee binding')
    rbefore = check_scheduled(evaluate, r, rf, at_outer, 'before-quote')
    rhold = check_scheduled(evaluate, r, rf, at_outer, 'hold')
    rcommit = check_scheduled(evaluate, r, rf, at_outer, 'commit')
    ro = check_work_or_construction(evaluate, r, rf, at_outer, 0, needs_parent=ident(outer))
    rt = ro['terminal']
    need([a['name'] for a in rt['current_operands']] == ['one', 'one'] and
         len(set(rt['assignments'])) == 2, 'ready ruled call erased one aliased position or supplier')
    for e in (rw, rbefore, rhold, rcommit, ro):
        release_account(e)
    save_offer(output, 'RULED-SUPPLIERS', r)
    notes['ruled_suppliers'] = {'base': 'RULED-SUPPLIERS.offer.json', 'alias': ralias,
                               'body W-1 while ruled call waits': rw, 'outer W-1': ro,
                               'outer before Quote': rbefore, 'outer hold': rhold, 'outer Commit': rcommit}

    s, (sb,) = make_offer('a3a-pair', [('let', 'init', 'literal')], start='Q0197-stop-structural-site')
    sf = funded(s)
    need(sf['value'] == 1, 'structural control wrong funded value')
    illegal = copy.deepcopy(s)
    illegal['context']['schedule'] = {'selection': [sb['outer_definition'], sb['outer_occurrence'], 1],
                                      'after': 'before-quote', 'cause': 'illegal-structural-target'}
    actual = evaluate(illegal)
    need(actual['phase'] == 'DocumentError' and not actual['paid'] and actual['sample'] is None,
         'structural site incorrectly acquired a priced stop')
    save_offer(output, 'STRUCTURAL-HOOK-REFUSAL', illegal)
    notes['invalid_structural_hook'] = actual

    (output / 'CONTROL-RESULTS.json').write_text(serialized(notes), encoding='utf-8')
    print('4 source-model control programs; 12 priced stop variants plus a rejected structural hook; all checked')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', required=True, type=Path)
    main(p.parse_args().output)
