"""Runs every document of edition 4's test set with the rules of PAGE.md and compares with the frozen records:
each event's site, visit, phase, payment, request, deficits, row, digits read and possible widths, and the ending.
usage: python3 replay.py FOLDER-OF-THE-SET [zero [part parts]]     (compiler/m2/editions/E4/tests of the tree with the eight patches)"""
import collections, json, lzma, sys
import ops
from run import Run, deep

def start_of(l):
    try: d = json.loads(l); return d.get('start') if isinstance(d, dict) and isinstance(d.get('start'), str) else None
    except ValueError: return None

def ranges(q): return [[q_[0], q_[1], q_[2], q_[3]] for q_ in q]
def of(line): return [[r['position'], r['first'], r['last'], r['sweep']] for r in line]

def compare(doc, lines, zero):
    r = Run(doc, zero).go(); bad = []
    ev = [l for l in lines if l['kind'] == 'private-event']
    if len(ev) != len(r.events): bad.append(('events', len(ev), len(r.events)))
    for l, e in zip(ev, r.events):
        q = e['q']
        want = [l['site'], l['visit'], l['event_debit'], l['balances_before'], l['phase']]
        have = [e['site'], e['visit'], list(e['paid']), list(e['before']), 'Commit' if e['paid'][0] else e['phase']]
        seen['event'] += 1
        for f in l['fragments']:
            pr = f.get('e4_price')
            if pr:
                want.append(pr['route']); have.append(q.row); seen['row ' + q.row] += 1
                if 'R' in pr and q.letters: want += [pr['R'], pr['T'], pr['gamma']]; have += [q.letters[k] for k in 'RTg']
            if f['phase'] == 'SizePass' and q.kind == 'sized' and 'digit_ranges' in f:
                want.append(of(f['digit_ranges'])); have.append(ranges(q.size)); seen['size pass'] += 1
            if f['phase'] == 'Stage' and 'digit_ranges' in f:
                want.append(of(f['digit_ranges'])); have.append(ranges(q.emit)); seen['emission'] += 1
            if f['phase'] == 'Stage' and 'order_witness' in f and 'digit_ranges' in f['order_witness']:
                want.append(of(f['order_witness']['digit_ranges'])); have.append(ranges(q.emit)); seen['compare digits'] += 1
            if 'width_evidence' in f and not q.certified:
                s = f['width_evidence']['possible_widths']
                w = s['members'] if s['kind'] == 'set' else [s['lower'], s['upper']]
                want.append([min(w), max(w)]); have.append(list(ops.ends(q.S))); seen['possible widths'] += 1
        if l['deficits'] and l['deficits'] != [0, 0]: want.append(l['deficits']); have.append(list(e.get('deficits', ()))); seen['deficits'] += 1
        if want != have: bad.append((want, have)); break
    p = lines[-1]['projection']
    end = {k: p[k] for k in ('result', 'failure', 'stop') if k in p}
    if end != r.end: bad.append((end, r.end))
    return bad

seen = collections.Counter()
if __name__ == '__main__':
    folder, zero = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'pair'
    part, parts = map(int, sys.argv[3:5]) if len(sys.argv) > 4 else (0, 1)
    starts = open(folder + '/starts.jsonl', encoding='utf-8', newline='\n').readlines()[part::parts]
    names = {start_of(l) for l in starts}
    recs = {}
    for l in lzma.open(folder + '/records.jsonl.xz', 'rt', encoding='utf-8'):
        if ', "ordinary", ' not in l and '"ordinary",' not in l[:200]: continue
        n, o, t = json.loads(l)
        if o == 'ordinary' and n in names: recs[n] = [json.loads(x) for x in t.splitlines()]
    def work():
        ok, skipped, bad = 0, 0, []
        for l in starts:
            try: doc = json.loads(l)
            except ValueError: skipped += 1; continue
            lines = recs.get(doc.get('start'), []) if isinstance(doc, dict) else []
            if not lines or lines[0]['kind'] == 'pre-entry': skipped += 1; continue
            b = compare(doc, lines, zero)
            if b: bad.append((doc['start'], b[0]))
            else: ok += 1
        return ok, skipped, bad
    ok, skipped, bad = deep(work)
    print(f'{ok} runs agree, {len(bad)} differ, {skipped} documents that are refused or end in a report before the entry were not run')
    for b in bad[:6]: print('DIFFERS', b[0], str(b[1])[:600])
    if zero == 'pair': print(dict(sorted(seen.items())))
