"""Card 0197 author's stop derivation from funded traces, not native evidence."""

import copy
import hashlib
import json


class EvidenceMismatch(Exception):
    pass


def need(predicate, message):
    if not predicate:
        raise EvidenceMismatch(message)


def ident(row):
    if row is None:
        return None
    return (row.get('site'), row.get('visit'), row.get('activation'))


def encoded(offer):
    """Preserve ordered written members; end the reconstructed offer with LF."""
    return (json.dumps(offer, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')


def digest(offer):
    return hashlib.sha256(encoded(offer)).hexdigest()


def sum_debit(events):
    return tuple(sum(e['debit'][i] for e in events) for i in range(2))


def paid_signature(e):
    # Available changes with the grant. The reached event/debit does not.
    return (ident(e), e.get('ordinal'), tuple(e['debit']))


def event_selection(event):
    return [event['definition'], event['occurrence'], event['visit']]


def work_is_unmeasured(full_event):
    return full_event.get('row') in ('add.natural', 'sub.natural')


def check_reported_cut(run, target, phase, prefix, grant, *, needs_parent=None):
    terminal = run.get('terminal') or {}
    need(run.get('phase') == phase, 'wrong terminal phase')
    need(ident(terminal) == ident(target), 'wrong terminal site/visit/activation')
    seen_paid = run.get('paid')
    need(seen_paid is not None, 'missing paid stream')
    need(list(map(paid_signature, seen_paid)) == list(map(paid_signature, prefix)), 'paid prefix mismatch')
    spent = sum_debit(prefix)
    expected_available = [grant[i] - spent[i] for i in range(2)]
    exp_sample = [[0, 0], expected_available]
    need(run.get('sample') == exp_sample, 'selected unpaid sample/availability mismatch')
    if needs_parent is not None:
        dynamic_frames = terminal.get('pending')
        need(dynamic_frames is not None, 'missing pending stack')
        need(any(ident(f) == needs_parent for f in dynamic_frames) or
             ident(terminal) == needs_parent,
             'expected outer dynamic frame not waiting/attempting')
    return terminal, exp_sample, spent


def cut_variant(offer, target, prefix, axis):
    spent = sum_debit(prefix)
    q = target['debit']
    need(len(q) == 2 and q[axis] > 0, 'one-unit shortage impossible on this axis')
    g = [spent[i] + q[i] - int(i == axis) for i in range(2)]
    changed = copy.deepcopy(offer)
    # Do not change the frozen program/context/ID. This is a separately identified
    # purchase by grant+selection binding and the exact transformed offer hash.
    changed['grant'] = {'W': g[0], 'C': g[1]}
    changed['selection'] = event_selection(target)
    return changed, g


def known_request(terminal):
    requested = terminal.get('requested')
    if requested is None:
        return None
    return list(requested)


def check_work_or_construction(evaluate, offer, full, idx, axis, *, needs_parent):
    target = full['paid'][idx]
    prefix = full['paid'][:idx]
    variant, g = cut_variant(offer, target, prefix, axis)
    run = evaluate(variant)
    phase = ('WorkCheck', 'ConstructionCheck')[axis]
    terminal, exp_sample, spent = check_reported_cut(run, target, phase, prefix, g, needs_parent=needs_parent)
    request = known_request(terminal)
    q = list(target['debit'])
    need(terminal.get('event_debit') == [0, 0] and terminal.get('outstanding_final') == [0, 0],
         'refusal published debit or left a reservation')
    need(terminal.get('committed_pair') == list(spent) and terminal.get('committed_prefix') == idx,
         'terminal accounting differs from independently summed prefix')
    need('Stage' not in terminal.get('logical_steps', []) and 'commit' not in terminal,
         'refusal staged or committed an event')
    need(request is not None and len(request) == 2 and request[0] == q[0], 'wrong quoted work')
    if axis == 0 and work_is_unmeasured(target):
        need(request[1] is None and request[0] == q[0], 'natural work refusal read a result size')
        # Do not claim q[1] was measured even though the funded control provides a size.
    else:
        need(request == q, 'wrong exact quote')
    need(q[axis] - exp_sample[1][axis] == 1, 'not exactly one unit short')
    deficits = terminal.get('deficits')
    need(isinstance(deficits, list) and len(deficits) == 2 and deficits[axis] == 1,
         'terminal did not record the one-unit limiting deficit')
    released = terminal.get('released', [])
    if axis == 1 and work_is_unmeasured(target):
        need(released == [[q[0], 0]], 'natural sizing WorkHold not released exactly once')
    else:
        need(released == [], 'release recorded despite no reservation at pure refusal')
    if target.get('form') in ('call-plain', 'call-ruled'):
        donors = terminal.get('assignments', [])
        ops = terminal.get('current_operands', [])
        need(donors and len(set(donors)) == len(donors) and donors == [p['supplier'] for p in ops] and
             all(type(k) is int and 1 <= k <= idx for k in donors), 'wrong ready-call supplier assignment')
        earlier = [n for e in prefix for n in e.get('assignments', [])]
        need(not set(earlier).intersection(donors), 'ready call reused an earlier supplier assignment')
        if target.get('form') == 'call-ruled':
            matchs = [m for m in run.get('structural', []) if ident(m) == ident(terminal) and
                      m.get('kind') == 'rule-selection']
            need(len(matchs) == 1 and matchs[0].get('status') == 'unreached',
                 'ruled allowance refusal lacks its unreached record')
    return {
        'phase': phase, 'target': list(ident(target)), 'ordinal_if_paid': idx + 1,
        'selection': event_selection(target),
        'grant': g, 'spent': list(spent), 'normal_request': q, 'requested': request,
        'sample': exp_sample, 'offer_sha256': digest(variant), 'terminal': terminal,
        'cuts': run.get('cuts', []),
    }


def check_scheduled(evaluate, offer, full, idx, hook, *, needs_parent=None, reach_selector=None):
    """Actual E3 priced interruption; not an allowance refusal."""
    target = full['paid'][idx]
    selection = event_selection(target)
    changed = copy.deepcopy(offer)
    cause = '0197-stop-control'
    changed['context']['schedule'] = {'selection': selection, 'after': hook, 'cause': cause}
    changed['selection'] = reach_selector if reach_selector is not None else selection
    g = [changed['grant']['W'], changed['grant']['C']]
    run = evaluate(changed)
    need(run.get('phase') == 'HostStop', 'legal priced hook did not stop')
    terminal = run.get('terminal') or {}
    need(ident(terminal) == ident(target), 'wrong host stop identity')
    prefix = full['paid'][:idx + int(hook == 'commit')]
    need(list(map(paid_signature, run['paid'])) == list(map(paid_signature, prefix)), 'host stop changed paid prefix')
    spent = sum_debit(prefix)
    selected = next((e for e in prefix if event_selection(e) == changed['selection']), None)
    exp_sample = (
        [list(selected['debit']), list(selected['available'])] if selected else
        [[0, 0], [g[i] - spent[i] for i in range(2)]]
    )
    need(run.get('sample') == exp_sample, 'wrong host-stop observer sample')
    if needs_parent is not None:
        need(any(ident(f) == needs_parent for f in terminal.get('pending', [])), 'host stop lost inspected outer frame')
    stop = terminal.get('stop')
    need(isinstance(stop, dict) and stop.get('after') == hook and stop.get('cause') == cause, 'missing/misbound host-stop subobject')
    need(stop.get('committed_prefix') == len(prefix) and stop.get('committed_pair') == list(spent), 'misbound host-stop prefix')
    q = list(target['debit'])
    need(stop.get('outstanding_at_stop') == (q if hook == 'hold' else [0, 0]), 'wrong host-stop outstanding pair')
    need(terminal.get('released', []) == ([q] if hook == 'hold' else []), 'wrong host-stop hold release')
    if hook == 'before-quote':
        need(terminal.get('requested') is None and terminal.get('attempted_debit') is None, 'before-Quote hook made an attempt')
        need(not terminal.get('logical_steps') and not terminal.get('assignments') and not terminal.get('holds'),
             'before-Quote hook asked, assigned or held anything')
    if hook == 'hold':
        need('Stage' not in terminal.get('logical_steps', []) and 'commit' not in terminal,
             'hold hook staged or published a Commit')
    if target.get('form') == 'call-ruled':
        need(not any(ident(m) == ident(terminal) and m.get('kind') == 'rule-selection'
                     for m in run.get('structural', [])), 'ruled host stop ran a match before transfer')
    return {
        'phase': 'HostStop', 'hook': hook, 'target': list(ident(target)), 'ordinal_if_paid': idx + 1,
        'grant': g, 'spent': list(spent), 'normal_request': q, 'sample': exp_sample,
        'offer_sha256': digest(changed), 'terminal': terminal, 'cuts': run.get('cuts', []),
        'observer_selection': changed['selection'],
    }


def release_account(snapshot):
    """Check source-fixed evidence, without guessing the full physical O9 walk."""
    t = snapshot['terminal']
    stack = t.get('pending', [])
    open_subjects = [ident(f) for f in stack
                     if f.get('form') == 'analysis' and f.get('waiting', {}).get('role') == 'subject']
    need(list(map(ident, snapshot.get('cuts', []))) == list(reversed(open_subjects)),
         'pending subject cut sequence differs from reverse actual nesting')
    return {
        'reservation_release_sequence': t.get('released', []),
        'analysis_subject_cut_sequence': [list(k) for k in reversed(open_subjects)],
        'ready_event_live_operand_positions': t.get('current_operands', []),
        'waiting_frames_outer_to_inner': stack,
        'lexical_bindings_by_live_activation': t.get('owning', []),
        'physical_O9_holder_order': 'unavailable: E3 names O9, but full O9 is outside the sealed inputs',
    }


def locate(reached, site, *, parent_site=None, required_role=None, required_slot=None):
    candidates = []
    for row in reached:
        if row.get('site') != site:
            continue
        p = row.get('parent') or {}
        if parent_site is not None and p.get('site') != parent_site:
            continue
        if required_role is not None and p.get('role') != required_role:
            continue
        if required_slot is not None and p.get('slot') != required_slot:
            continue
        if row.get('finished'):
            candidates.append(row)
    need(len(candidates) == 1, f'expected one finished dynamic reach: {site!r} ({len(candidates)})')
    return candidates[0]


def boundary_targets(full, outer, inner):
    """Split immediate continuation and own Quote; neither invents a structural price."""
    bins = full['paid']
    outer_key = ident(outer)
    begin = inner['paid_prefix_before']
    end = inner['paid_prefix_after']
    outer_end = outer['paid_prefix_after']
    need(0 <= outer['paid_prefix_before'] <= begin <= end <= outer_end <= len(bins), 'inconsistent dynamic containment')
    need(ident(inner.get('parent')) == outer_key, 'written/dynamic child not attached to the nominated outer visit')
    own_indices = [i for i in range(end, outer_end) if ident(bins[i]) == outer_key]
    need(len(own_indices) <= 1, 'multiple Quotes for one outer reach')
    return {
        'inner': end - 1 if begin < end else None,
        'next_within_outer': end if end < outer_end else None,
        'next_anywhere': end if end < len(bins) else None,
        'own_after_return': own_indices[0] if own_indices else None,
    }


def json_name(name):
    return json.dumps(name, ensure_ascii=False, separators=(',', ':'), sort_keys=True)


def alias_summary(snapshot, outer, inner):
    """Logical position-level identity, never a physical owner-count theorem."""
    t = snapshot['terminal']
    outer_names = {}
    inner_names = {}
    outside_names = {}
    ready = t.get('current_operands', [])
    frames = t.get('pending', [])
    outer_key, inner_key = ident(outer), ident(inner)
    outer_at = next((i for i, f in enumerate(frames) if ident(f) == outer_key), None)
    inner_at = next((i for i, f in enumerate(frames) if ident(f) == inner_key), None)

    def add(into, label, values):
        for pos in values:
            if 'name' in pos and pos['name'] is not None:
                k = json_name(pos['name'])
                into.setdefault(k, []).append([label, pos.get('role'), pos.get('slot'), pos.get('origin')])

    if outer_at is not None:
        for f in frames[:outer_at + 1]:
            add(outside_names, f.get('site'), f.get('obtained', []))
        enclosing = frames[outer_at]
        add(outer_names, enclosing.get('site'), enclosing.get('obtained', []))
        for owner in t.get('owning', []):
            add(outside_names, owner.get('binder'), [owner])
        first_inner = inner_at if inner_at is not None else outer_at + 1
        for f in frames[first_inner:]:
            add(inner_names, f.get('site'), f.get('obtained', []))
        add(inner_names, t.get('site'), ready)
        # A callee binding inside the inner occurrence, unlike an outer waiting
        # argument, belongs to its fresh activation. Keep this as a separate
        # classification rather than move it into the expression slot ledger.
        lexical_inner = {}
        if inner.get('form') in ('call-plain', 'call-ruled'):
            terminal_activation = t.get('activation')
            if terminal_activation != inner.get('activation'):
                for owner in t.get('owning', []):
                    if owner.get('activation') == terminal_activation:
                        add(lexical_inner, owner.get('binder'), [owner])
        lexical_shared = {k: [outer_names[k], lexical_inner[k]] for k in sorted(outer_names.keys() & lexical_inner.keys())}
    else:
        lexical_shared = {}
    different_places = {k: [outer_names[k], inner_names[k]] for k in sorted(outer_names.keys() & inner_names.keys())}
    formed_inner_only = {k: v for k, v in inner_names.items() if k not in outside_names and
                         isinstance(json.loads(k), list) and json.loads(k)[:1] == ['formed']}
    return {'shared_pending_outer_and_inner_names': different_places,
            'shared_outer_position_and_inner_callee_binding_names': lexical_shared,
            'formed_names_only_in_inner_operand_frames': formed_inner_only,
            'ownership_scope': 'nominal outer and observed inner positions, excluding ancestors and live lexical names from fresh-only; does not count physical holders'}
