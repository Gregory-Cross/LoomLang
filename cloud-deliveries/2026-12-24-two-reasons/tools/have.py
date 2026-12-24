"""What a set of starts does at each planned stop, by its runs and not by its names.
python3 -B tools/have.py EVALUATOR STARTS.jsonl...    (or folders of .json files)
Each start with a schedule is run once as it is and once with the stop moved to `commit` of the same event:
the second run tells which refusal the event would have had by itself. A call is run a third time without a
schedule, for two seconds at most, to see whether a rule fits. Without a schedule: does an event lack both?"""
import collections, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def run(ev, d):
    b = json.dumps(d, separators=(',', ':'), ensure_ascii=False).encode() + b'\n'
    p = subprocess.run(['timeout', '2', ev, '%s/%s' % (d['batch'], d['start']), 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True)
    return p.returncode, [json.loads(x) for x in p.stdout.splitlines()] if p.returncode == 0 else []
def row(e):
    n = e['event']; q = e['fragments'][0] if e['fragments'] else {}
    pr = q.get('e4_price') or {}
    if pr: return pr['route'] + (' far' if 'header_size' in q else '') + (' certified' if q['requested'][0] is None else '')
    if 'b8_price' in q: p = q['b8_price']; return 'compare.wrong-kind' if p['route'] == 'wrong-kind' else 'compare'
    if n in ('add', 'sub'): return n + ('.wrong-kind' if 'wrong_kind_%s_price' % n in q else '.natural')
    if n in ('length', 'get'):
        h = [x['kind'] for x in q['operand_headers']]
        return n + ('.wrong-kind' if h[0] != 'tuple' or h[1:] not in ([], ['natural']) else '')
    return n
def lack(e, lines):
    if e['terminal'].get('stop', {}).get('axis') == 'work':
        f = e['fragments'][-1]; W, C = e['balances_before']
        c = e['requested'][1]
        if c is None: ev = f.get('width_evidence', {}); short = {'short': 'WC', 'sufficient': 'W'}.get(ev.get('classification'), 'W?')
        else: short = 'WC' if c > C else 'W'
        return short
    if e['terminal'].get('stop', {}).get('axis') == 'construction': return 'C'
    for s in (x for x in lines if x.get('transition') == 'rule-selection' and x['site'] == e['site'] and x['visit'] == e['visit']):
        if s['selection'] == 'unmatched': return 'U'
    for f in e['fragments']:
        if f['phase'] == 'PositionCheck' and not f['in_range']: return 'X'
    return '-'
def look(ev, d):
    sch = d['context']['schedule'] if isinstance(d.get('context'), dict) else None
    if isinstance(sch, dict):
        a = run(ev, d)
        if a[0] or 'report' in a[1][-1]: return [('no entry', sch.get('after'), '')]
        f = json.loads(json.dumps(d)); f['context']['schedule']['after'] = 'commit'; _, L = run(ev, f)
        t = sch['selection']; e = [x for x in L if x['kind'] == 'private-event' and [x['definition'], x['occurrence'], x['visit']] == t]
        if not e: return [('never reached', sch['after'], '')]
        why = lack(e[0], L)
        if e[0]['event'] == 'call' and why == '-':
            f['context']['schedule'] = 'no-external-interruption'; why = lack(e[0], run(ev, f)[1])
        return [(row(e[0]), sch['after'], why)]
    c, L = run(ev, d); out = []
    for e in L:
        if e['kind'] == 'private-event':
            k = lack(e, L)
            if k != '-': out.append((row(e), 'no stop', k))
    return out
def docs(p):
    p = Path(p)
    if p.is_dir():
        out = []
        for f in sorted(p.rglob('*.json')):
            try: out.append(json.loads(f.read_bytes()))
            except ValueError: pass                             # edition 3 has documents that are no JSON
        return out
    return [json.loads(l) for l in p.read_bytes().split(b'\n') if l]
if __name__ == '__main__':
    n = collections.defaultdict(list); ds = [d for p in sys.argv[2:] for d in docs(p) if isinstance(d, dict) and 'start' in d and 'program' in d]
    with ThreadPoolExecutor(4) as ex:
        for d, got in zip(ds, ex.map(lambda d: look(sys.argv[1], d), ds)):
            for g in got: n[g].append(d['start'])
    print(len(ds), 'starts')
    for g in sorted(n): print('%-28s %-13s %-4s %4d  %s' % (*g, len(n[g]), ' '.join(n[g][:4])))
