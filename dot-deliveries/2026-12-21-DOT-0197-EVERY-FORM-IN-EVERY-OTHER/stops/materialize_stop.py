"""Recover exact generated offer bytes, or decode the private logical ledger."""

import argparse
import copy
from hashlib import sha256
import json
from pathlib import Path
import sys

from run_stops import DELIVERY, make_offer, serialized
from stop_replay import encoded, need


def read(pattern, root):
    for f in sorted(root.glob(pattern)):
        for line in f.read_text(encoding='utf-8').splitlines():
            yield json.loads(line)


def reconstruct(base_row, detail_row):
    recipe = base_row['base_recipe']
    if recipe == 'cover.make_offer(profile, [pair])':
        p, *pair = base_row['pair']
        base, _ = make_offer(p, [pair])
    else:
        base = json.loads((DELIVERY / recipe).read_text(encoding='utf-8'))
    src = copy.deepcopy(base)
    w, c = detail_row['grant']
    src['grant'] = {'W': w, 'C': c}
    src['selection'] = detail_row['selection']
    result = encoded(src)
    need(sha256(result).hexdigest() == detail_row['offer_sha256'], 'offer bytes fail binding')
    return result


def decode(detail, data, facts):
    d = copy.deepcopy(detail)
    if 'ownership_same_as' in d:
        sibling = data[d['ownership_same_as'], tuple(d['pair']), d['role']]
        for k in ('pending', 'owning', 'current_operands'):
            d['terminal'][k] = copy.deepcopy(sibling['terminal'][k])
    tr = d['terminal']
    if 'pending' in tr:
        tr['pending'] = [{**f, 'obtained': [facts[i] for i in f['obtained']]} for f in tr['pending']]
    for k in ('owning', 'current_operands', 'open_subjects'):
        if k in tr:
            tr[k] = [facts[i] for i in tr[k]]
    d['cuts'] = [facts[i] for i in d.get('cuts', [])]
    return d


def main():
    p = argparse.ArgumentParser()
    p.add_argument('offer_sha256', nargs='?')
    p.add_argument('--verify-all', action='store_true')
    p.add_argument('--role')
    p.add_argument('--pair', nargs=4)
    p.add_argument('--evidence', action='store_true')
    p.add_argument('--replay', type=Path, default=Path(__file__).resolve().parent / 'replay')
    args = p.parse_args()
    index = {tuple(row['pair']): row for row in read('STOP-INDEX-*.jsonl', args.replay)}
    details = {(row['offer_sha256'], tuple(row['pair']), row['role']): row
               for row in read('STOP-DETAIL-*.jsonl', args.replay)}
    facts = {row['id']: row['data'] for row in read('STOP-FACTS-*.jsonl', args.replay)}
    if args.verify_all:
        found = 0
        for (digest, pair, role), row in details.items():
            i = index[pair]
            need(i['runs'].get(role + ('-C' if row['phase'] == 'ConstructionCheck' else '')) == digest,
                 'detail and pair index binding differ')
            reconstruct(i, row)
            decoded = decode(row, details, facts)
            for f in decoded['terminal']['pending']:
                need(type(f['waiting']['role']) is str and
                     [x['slot'] for x in f['obtained']] == list(range(len(f['obtained']))) and
                     all('origin' in x and 'name' in x for x in f['obtained']), 'invalid pending positions')
            found += 1
        need(sum(len(r['runs']) for r in index.values()) == found, 'missing detail for indexed trial')
        print(f'{len(index)} pair rows, {found} exact transformed offer hashes and logical ledger rows verified')
        return
    if not args.offer_sha256:
        p.error('an offer digest or --verify-all is required')
    matches = [row for (h, pair, role), row in details.items() if h == args.offer_sha256 and
               (args.pair is None or list(pair) == args.pair) and (args.role is None or role == args.role)]
    need(bool(matches), 'no matching stop record')
    if args.evidence:
        for row in matches:
            sys.stdout.write(serialized(decode(row, details, facts)))
    else:
        sys.stdout.buffer.write(reconstruct(index[tuple(matches[0]['pair'])], matches[0]))


if __name__ == '__main__':
    main()
