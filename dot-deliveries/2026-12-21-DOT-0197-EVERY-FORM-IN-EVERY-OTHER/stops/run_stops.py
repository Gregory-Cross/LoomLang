"""Replay Card 0197's classified representatives with exact reduced grants.

Run this only after the sealed baseline replay is frozen. No native programs,
no installed evaluator, and no unlisted expected-file inputs are read.
"""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

DELIVERY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DELIVERY))

from cover import make_offer, taxonomy
from evaluator import evaluate
from stop_replay import (EvidenceMismatch, alias_summary, boundary_targets,
                         check_work_or_construction, ident, locate, need,
                         release_account)


def serialized(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n'


def display_target(x):
    if x is None:
        return '-'
    target = x['target']
    return '%s#%d@%d' % (target[0], target[1], target[2])


class Shards:
    def __init__(self, destination, prefix):
        self.destination = destination
        self.prefix = prefix
        self.files = []
        self.buf = bytearray()
        self.file_index = 0

    def add(self, row):
        payload = serialized(row).encode('utf-8')
        if len(self.buf) + len(payload) > 294_000 and self.buf:
            self.flush()
        need(len(payload) <= 294_000, 'private logical row exceeds shard budget by itself')
        self.buf.extend(payload)

    def flush(self):
        if self.buf:
            self.file_index += 1
            path = self.destination / ('%s-%02d.jsonl' % (self.prefix, self.file_index))
            path.write_bytes(self.buf)
            self.files.append({'file': path.name, 'bytes': len(self.buf), 'sha256': sha256(self.buf).hexdigest()})
            self.buf.clear()


class DeduplicatedEvidence:
    """Content dictionary for logical hold-position metadata, not semantic aliasing."""

    def __init__(self, facts, stops):
        self.facts = facts
        self.stops = stops
        self.fact_ids = {}

    def ref(self, row):
        key = serialized(row)
        if key not in self.fact_ids:
            n = len(self.fact_ids) + 1
            self.fact_ids[key] = n
            self.facts.add({'id': n, 'data': row})
        return self.fact_ids[key]

    def add(self, row):
        # Keep the private logical facts the card asks for; the exact model
        # terminal can also be regenerated from funded_start, grant, selection,
        # and the canonical transformed offer hash. This is not a wire capture.
        keep = ('assignments', 'holds', 'logical_steps', 'deficits', 'current_operands', 'pending',
                'owning', 'open_subjects', 'construction_width_range', 'construction_deficit_range',
                'symbolic_construction_deficit', 'construction_status', 'definition_called', 'jump')
        stored = {**row, 'terminal': {k: row['terminal'][k] for k in keep if k in row['terminal']}}
        stored.pop('physical_O9_holder_order', None)  # uniform in summary and schema
        if not stored.get('reservations_released'):
            stored.pop('reservations_released', None)
        if not stored.get('analysis_subject_cuts_in_order'):
            stored.pop('analysis_subject_cuts_in_order', None)
        tr = stored['terminal']
        if 'pending' in tr:
            tr['pending'] = [{**f, 'obtained': [self.ref(v) for v in f['obtained']]} for f in tr['pending']]
        for key in ('current_operands', 'owning', 'open_subjects'):
            if key in tr:
                tr[key] = [self.ref(v) for v in tr[key]]
        if 'cuts' in stored:
            stored['cuts'] = [self.ref(v) for v in stored['cuts']]
        if 'aliases' in stored:
            a = stored['aliases']
            stored['aliases'] = {k: v for k, v in a.items() if k != 'ownership_scope' and v}
            if not stored['aliases']:
                stored.pop('aliases')
        self.stops.add(stored)


def check_waiting_places(record, pair, outer, role):
    """Independent syntactic expectations for the common pending positions."""
    _, op, slot, _ = pair
    terminal = record['terminal']
    # Before the inner returns, the outer is waiting for this exact position;
    # independent left-to-right rules prohibit early visibility of later slots.
    if role == 'inside-inner':
        frames = [f for f in terminal['pending'] if ident(f) == ident(outer)]
        need(len(frames) == 1 and frames[0]['waiting']['role'] == slot, 'wrong outer waiting position')
        f = frames[0]
        want = 1 if slot in ('field-later', 'arg-later', 'right', 'index') else 0
        need(len(f['obtained']) == want and [v['slot'] for v in f['obtained']] == list(range(want)),
             'wrong outer completed-position prefix at inner cut')
        if slot == 'field-later':
            vals = f['obtained']
            need(type(vals[0].get('contribution')) is int and vals[0]['contribution'] > 0,
                 'tuple lost the earlier field contribution')
        if slot in ('right', 'index'):
            need(all('contribution' not in v for v in f['obtained']),
                 'parent measured a binary operand before its Quote')
    elif ident(terminal) == ident(outer):
        args = terminal.get('current_operands', [])
        need([v['slot'] for v in args] == list(range(len(args))), 'ready outer operands lost written position order')
        if op in ('tuple', 'case'):
            need(all(type(v.get('contribution')) is int and v['contribution'] > 0 for v in args),
                 'ready formation did not retain every contribution')


def snapshot(offer, full, i, n, role, pair, outer, inner):
    record = check_work_or_construction(evaluate, offer, full, i, n, needs_parent=ident(outer))
    check_waiting_places(record, pair, outer, role)
    release = release_account(record)
    record['reservations_released'] = release['reservation_release_sequence']
    record['analysis_subject_cuts_in_order'] = release['analysis_subject_cut_sequence']
    record['physical_O9_holder_order'] = 'UNKNOWN: full O9 is not among sealed inputs'
    if role == 'inside-inner':
        record['aliases'] = alias_summary(record, outer, inner)
    record['role'] = role
    record['pair'] = pair
    return record


def brief(row):
    if row is None:
        return None
    prefix = ('phase', 'target', 'ordinal_if_paid', 'grant', 'spent', 'normal_request', 'requested',
              'sample', 'offer_sha256', 'analysis_subject_cuts_in_order')
    return {x: row[x] for x in prefix}


def result_id(reach):
    return reach.get('result_id', reach.get('value_name'))


def find_outer_inner(full, site_binding):
    entries = full['reached']
    inner = locate(entries, site_binding['inner_site'], parent_site=site_binding['outer_site'])
    p = inner['parent']
    need(p.get('form') == site_binding['outer'] and p.get('role') == site_binding['slot'] and
         inner.get('form') == site_binding['inner'], 'bound site has wrong reached form or position')
    matches = [e for e in entries if e.get('finished') and ident(e) == ident(p) and e.get('form') == p.get('form')]
    if not matches and p.get('form') == 'rule':
        # `rule` is the selected body parent in the pair trace, not a new
        # priced/serialized execution event. Its ordinary incoming call
        # already committed; its continuation ends with this selected body.
        callers = [e for e in entries if e.get('finished') and ident(e) == ident(p) and e.get('form') == 'call-ruled']
        selected = [e for e in full.get('structural', []) if ident(e) == ident(p) and
                    e.get('kind') == 'rule-selection' and e.get('status') == 'selected' and
                    e.get('rule') == p.get('slot') and e.get('callee_activation') == inner['activation'] and
                    e.get('paid_prefix') == inner['paid_prefix_before']]
        need(len(callers) == 1 and len(selected) == 1, 'no witnessed rule body and its selected payer')
        need(callers[0]['paid_prefix_after'] == inner['paid_prefix_after'], 'rule return made a second payment')
        matches = [{**callers[0], 'form': 'rule', 'paid_prefix_before': inner['paid_prefix_before']}]
    need(len(matches) == 1, 'outer dynamic frame missing or ambiguous')
    return matches[0], inner


def outcome_note(outer_form, slot):
    if outer_form == 'rule' or (outer_form == 'call-plain' and slot == 'body'):
        return 'call Commit preceded the body; body return/transfer has no second quote (E3:26,43,69)'
    if outer_form == 'let':
        return ('let extension is structural; actual body quote is a distinct event (E3:38,67)' if slot == 'init' else
                'let body return discharges/forwards structurally; no let-return quote (E3:38,43; LET:5–13)')
    if outer_form == 'analysis':
        return ('analysis selection is structural; mapped/else continuation can quote, outside-choice none has no successor in outer (E3:29,67)' if slot == 'subject' else
                'selected analysis continuation forwards; no later analysis quote (E3:29,43,67)')
    return 'the ready outer Quote is ordinary, after every written operand and their payments (E3:25–26,49–51)'


def census_case(offer, binding, full, records, *, construction=True):
    profile = offer['context']['descriptors']['profile']
    outer_form, slot, inner_form = (binding[k] for k in ('outer', 'slot', 'inner'))
    pair = [profile, outer_form, slot, inner_form]
    need(full['phase'] == 'Return', 'positive base did not return')
    need(len(full['paid']) < 200, 'positive base exceeds 199 committed events')
    outer, inner = find_outer_inner(full, binding)
    targets = boundary_targets(full, outer, inner)
    need(targets['inner'] is not None, 'no priced descendant: must be classified separately')
    need((targets['own_after_return'] is not None) == binding['outer_priced_after_inner'],
         'observed parent Quote after inner return contradicts form classification')
    checks = [('inside-inner', targets['inner'])]
    if targets['next_within_outer'] is not None:
        checks.append(('after-inner-first-priced-boundary', targets['next_within_outer']))
    if targets['own_after_return'] is not None and targets['own_after_return'] != targets['next_within_outer']:
        checks.append(('after-inner-own-outer-quote', targets['own_after_return']))
    summaries = {}
    for name, index in checks:
        work = snapshot(offer, full, index, 0, name, pair, outer, inner)
        work['funded_start'] = offer['start']
        records.add(work)
        summaries[name] = brief(work)
        if name == 'inside-inner':
            summaries['inside_aliases'] = work['aliases']
        if construction and full['paid'][index]['debit'][1] > 0:
            c = snapshot(offer, full, index, 1, name, pair, outer, inner)
            # Detailed ownership snapshots here are the same logical positions as W,
            # not a second independent reconstruction. Assert and store only deltas.
            need(c['terminal'].get('pending') == work['terminal'].get('pending'),
                 'changed pending ownership between W and C refusals at one boundary')
            need(c['terminal'].get('owning') == work['terminal'].get('owning'),
                 'changed live lexicals between W and C refusals at one boundary')
            need(c['terminal'].get('current_operands') == work['terminal'].get('current_operands'),
                 'changed live operand positions between W and C refusals at one boundary')
            c['funded_start'] = offer['start']
            c['ownership_same_as'] = work['offer_sha256']
            for k in ('pending', 'owning', 'current_operands'):
                c['terminal'].pop(k, None)
            c.pop('aliases', None)
            records.add(c)
            summaries[name + '-C'] = brief(c)
    immediate = targets['next_within_outer']
    own = targets['own_after_return']
    same_name = (result_id(outer) == result_id(inner)) if result_id(outer) is not None and result_id(inner) is not None else None
    return {
        'pair': pair, 'funded_start': offer['start'], 'status': 'CHECKED',
        'outer_id': list(ident(outer)), 'inner_id': list(ident(inner)),
        'inner_interval': [inner['paid_prefix_before'], inner['paid_prefix_after']],
        'outer_end': outer['paid_prefix_after'],
        'after_class': ('own-quote-immediate' if own == immediate else 'own-quote-after-other-prefix') if own is not None
                       else ('only-priced-continuation' if immediate is not None else 'no-priced-boundary-within-outer'),
        'after_source_note': outcome_note(outer_form, slot),
        'next_price_outside_outer': (list(ident(full['paid'][targets['next_anywhere']]))
                                     if immediate is None and targets['next_anywhere'] is not None else None),
        'inside_kind': ('own-priced-event' if ident(full['paid'][targets['inner']]) == ident(inner) else 'priced-descendant'),
        'same_funded_result_name': same_name,
        'funded_inner_result_name': result_id(inner), 'funded_outer_result_name': result_id(outer),
        'runs': summaries,
    }


def read_index(path):
    """Use the funded pack's index rather than generate duplicate positive programs."""
    for ln in path.read_text(encoding='utf-8').splitlines():
        entry = json.loads(ln)
        binding = entry.get('identity', entry)
        profile = entry.get('profile', binding.get('profile'))
        pair = tuple(binding[k] for k in ('outer', 'slot', 'inner'))
        offer_path = entry.get('offer', entry.get('offer_path', entry.get('file')))
        if isinstance(offer_path, str):
            path_offer = path.parent / offer_path
            if not path_offer.is_file():
                path_offer = DELIVERY / offer_path
            yield profile, pair, path_offer, binding
        else:
            raise EvidenceMismatch('coverage index has no base offer for ' + str((profile, pair)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--freeze', type=Path, required=True, help='sealed baseline freeze, after its verification')
    p.add_argument('--index', type=Path, action='append', default=[])
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--work-only', action='store_true', help='leave C variants to a separately reported replay')
    args = p.parse_args()
    freeze_hash = sha256(args.freeze.read_bytes()).hexdigest()
    need(len(args.freeze.read_bytes()) > 0, 'baseline freeze is empty')
    need(not any(args.output.glob('STOP-DETAIL-*.jsonl')), 'output already populated; use a clean destination')
    args.output.mkdir(exist_ok=True, parents=True)
    stack = {}
    if args.index:
        for index in args.index:
            for profile, pair, path_offer, binding in read_index(index):
                need((profile, pair) not in stack, 'duplicate indexed pair')
                stack[profile, pair] = path_offer, binding
    cache = {}
    runs = Counter()
    detail = Shards(args.output, 'STOP-DETAIL')
    dictionary = Shards(args.output, 'STOP-FACTS')
    evidence = DeduplicatedEvidence(dictionary, detail)
    rows = []
    for profile in ('a3a-pair', 'a3b-pair'):
        for pair in taxonomy(profile):
            key = (profile, pair)
            if args.index and key not in stack:
                rows.append({'pair': [profile, *pair], 'status': 'UNINDEXED'})
                runs[profile, 'UNINDEXED'] += 1
                continue
            if args.index:
                path_offer, binding = stack[key]
                if path_offer not in cache:
                    offer = json.loads(path_offer.read_text(encoding='utf-8'))
                    cache[path_offer] = (offer, evaluate(offer))
                offer, full = cache[path_offer]
            else:
                offer, (binding,) = make_offer(profile, [pair])
                full = evaluate(offer)
            try:
                row = census_case(offer, binding, full, evidence, construction=not args.work_only)
                row['base_recipe'] = str(path_offer.relative_to(DELIVERY)) if args.index else 'cover.make_offer(profile, [pair])'
                runs[profile, row['after_class']] += 1
                runs[profile, row['inside_kind']] += 1
                runs[profile, 'equal_funded_logical_result'] += int(row['same_funded_result_name'] is True)
                a = row['runs']['inside_aliases']
                runs[profile, 'equal_pending_frames'] += bool(a['shared_pending_outer_and_inner_names'])
                runs[profile, 'equal_outer_position_inner_callee_binding'] += bool(a['shared_outer_position_and_inner_callee_binding_names'])
                runs[profile, 'formed_name_inner_operand_only'] += bool(a['formed_names_only_in_inner_operand_frames'])
                for name in row['runs']:
                    if name == 'inside_aliases':
                        continue
                    runs[profile, 'C_variants' if name.endswith('-C') else 'W_variants'] += 1
            except EvidenceMismatch as ex:
                row = {'pair': [profile, *pair], 'status': 'MISMATCH', 'why': str(ex), 'funded_start': offer['start']}
            rows.append(row)
            runs[profile, row['status']] += 1
    detail.flush()
    dictionary.flush()
    # TSV for the scan; extensive ledger records stay in deterministic replay shards.
    fields = ['profile', 'outer', 'slot', 'inner', 'status', 'funded_start', 'inside_kind', 'inside_site',
              'inside_grant', 'after_class', 'first_after_site', 'first_after_grant', 'outer_quote_site',
              'outer_quote_grant', 'equal_funded_logical_result', 'equal_pending_frames', 'formed_name_inner_operand_only', 'why']
    with (args.output / 'STOP-MATRIX.tsv').open('w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(fields) + '\n')
        for row in rows:
            rr = row.get('runs', {})
            a = rr.get('inside-inner')
            b = rr.get('after-inner-first-priced-boundary')
            c = rr.get('after-inner-own-outer-quote')
            if row.get('after_class') == 'own-quote-immediate':
                c = b
            t = rr.get('inside_aliases', {})
            columns = [*row['pair'], row['status'], row.get('funded_start', '-'), row.get('inside_kind', '-'),
                       display_target(a), str(a['grant']) if a else '-', row.get('after_class', '-'),
                       display_target(b), str(b['grant']) if b else '-', display_target(c), str(c['grant']) if c else '-',
                       str(row.get('same_funded_result_name')), str(bool(t.get('shared_pending_outer_and_inner_names'))),
                       str(bool(t.get('formed_names_only_in_inner_operand_frames'))), row.get('why', row.get('after_source_note', '-'))]
            f.write('\t'.join(columns) + '\n')
    compact_rows = Shards(args.output, 'STOP-INDEX')
    for row in rows:
        details = {n: r['offer_sha256'] for n, r in row.get('runs', {}).items() if n != 'inside_aliases'}
        compact_rows.add({**row, 'runs': details})
    compact_rows.flush()
    results = {
        'freeze_sha256': freeze_hash,
        'data_basis': 'funded compact deck' if args.index else 'one-off cover.make_offer continuations',
        'construction_variants': not args.work_only,
        'counts': {p: dict(sorted((k, n) for (pp, k), n in runs.items() if pp == p))
                   for p in ('a3a-pair', 'a3b-pair')},
        'index_files': compact_rows.files,
        'detail_files': detail.files,
        'facts_files': dictionary.files,
        'limits': 'Source-model logical evidence only; O9 physical keeper identity and release order not purported captured.',
    }
    (args.output / 'STOP-TOTALS.json').write_text(serialized(results), encoding='utf-8')
    print(serialized(results), end='')
    return int(any(r['status'] != 'CHECKED' for r in rows))


if __name__ == '__main__':
    sys.exit(main())
