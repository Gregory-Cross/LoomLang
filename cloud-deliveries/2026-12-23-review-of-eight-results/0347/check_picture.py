"""Does a picture say what its record says?  usage: check_picture.py RECORD.jsonl PICTURE.svg  (or --dir REC_DIR SVG_DIR MODE)
Independent of draw.py. Reads only the <text> elements in document order, splits them into rows by their line number,
and compares with facts taken straight from the record: each row's site, price, balance, refusal, forming, activation, rule;
order and completeness of the rows; the end; the grant; the selected event. Then every number left over in a row must
belong to that row's facts (nothing invented)."""
import json, re, sys, unicodedata, xml.etree.ElementTree as ET
from pathlib import Path
def vis(s): return ''.join(c if c == ' ' or unicodedata.category(c)[0] not in 'CZ' else '\\u{%x}' % ord(c) for c in str(s))
def sq(s): return re.sub(r'\s', '', s)
def pr(p): return ','.join('–' if v is None else str(v) for v in p)
def check(rec, svg):
    R = [json.loads(l) for l in Path(rec).read_bytes().splitlines()]; bad = []
    T = [t.text or '' for t in ET.parse(svg).getroot().iter('{http://www.w3.org/2000/svg}text')]
    allt = sq(''.join(T))
    if R[0]['kind'] == 'pre-entry':
        def leaves(v): return [x for w in (v.values() if isinstance(v, dict) else v) for x in leaves(w)] if isinstance(v, (dict, list)) else [str(v)]
        return [f'refusal: {v!r} not shown' for v in leaves(R[0]['report']) if sq(vis(v)) not in allt], 0
    body, end = R[:-1], R[-1]['projection']; rows, head, cur = [], [], None
    for t in T:
        m = re.match(r'(?:L)?(\d+)(?:–(\d+))?(?:\. | W/C )(.*)', t)
        if m and (int(m[1]) == (rows[-1][1] + 1 if rows else 1)):
            cur = [int(m[1]), int(m[2] or m[1]), m[3]]; rows.append(cur)
        elif cur: cur[2] += '\n' + t
        else: head.append(t)
    h = sq(''.join(head))
    if not rows or rows[0][0] != 1 or rows[-1][1] != len(body): bad.append(f'rows cover {[r[:2] for r in rows][-1:]} of {len(body)}')
    if pr(body[0]['initial']) not in h: bad.append('grant not shown')
    if 'result' in end and sq(vis(end['result'])) not in h and 'morecharacters' not in h: bad.append('result not shown')
    if 'stop' in end and str(list(end['stop'].values())[0]) not in h: bad.append('stop not shown')
    if 'failure' in end and not all(sq(vis(v)) in h for v in [end['failure']['payload']['definition'], *end['failure']['payload']['arguments']]): bad.append('failure not shown')
    if 'available' in end and pr(end['available']) not in h: bad.append('selected availability not shown')
    facts = 0
    for lo, hi, txt in rows:
        X = body[lo - 1:hi]; s = sq(txt.split('Order and balances')[0].split('L = record')[0]); last = X[-1]; need = {}
        need['balance'] = pr(last.get('settled') or last['available'])
        if len(X) == 1:
            x = last; need['site'] = sq(vis(x['site']))
            if x['kind'] == 'private-event':
                need['event'] = x['event']; paid = 'commit' in x['terminal']
                if x['requested']: need['price'] = pr(x['requested'])
                if not paid or 'stop' in x['terminal']: need['refusal'] = x['terminal']['stop'].get('axis') or x['terminal']['stop']['cause']
                if paid and re.search('REFUSED|notpaid', s): bad.append(f'line {lo}: paid event shown as refused')
                if not paid and s.count('paid') > s.count('notpaid'): bad.append(f'line {lo}: refused event shown as paid')
                if x['visit'] > 1: need['visit'] = str(x['visit'])
                for f in x['fragments']:
                    if f['phase'] == 'Commit' and f['publication'].get('interned') is False: need['new value'] = str(f['publication']['reference'][1])
                    if f['phase'] == 'Commit' and 'activation' in f['publication']: need['activation'] = str(f['publication']['activation'])
                if x['terminal'].get('stop', {}).get('axis'): need['deficit'] = str([d for d in x['deficits'] if d][0])
            elif x['transition'] == 'rule-selection': need['rule'] = str(x['selected']['rule']) if 'selected' in x else x['selection']
            left = s.split('.' if '. ' not in txt else '\0')[-1]
            for v in sorted([str(v) for v in need.values()] + [sq(vis(x.get('target', ''))), str(x.get('activation')), *[str(z['rule']) for z in x.get('rejected', [])]] +
                            [sq(vis(json.dumps(f['publication'].get('reference'), ensure_ascii=False, separators=(',', ':'))).strip('"')) for f in x.get('fragments', []) if f['phase'] == 'Commit'] + [str(x.get('fragments') and any(0 for _ in ()))], key=len, reverse=True):
                if v: left = left.replace(v, ' ')
            extra = [n for n in re.findall(r'\d+', left) if n not in re.findall(r'\d+', json.dumps(x))]
            if extra: bad.append(f'line {lo}: numbers not in the record {extra}')
        else:
            P = [x for x in X if x['kind'] == 'private-event' and 'commit' in x['terminal']]
            need['paid count'] = f'{len(P)}paid'; need['sum of prices'] = pr([sum(x['event_debit'][i] for x in P) for i in (0, 1)])
        for k, v in need.items():
            facts += 1
            before = {'new value': r'(?:name|valueID)', 'deficit': r'(?:shortby|deficits\[(?:\d+,)*)', 'activation': r'(?:calls|→|activation)'}.get(k, r'(?<!\d)' if str(v)[0].isdigit() else '')
            if not re.search(before + re.escape(sq(str(v)).lower()) + r'(?!\d)', s.lower().replace('valueid', 'valueID')): bad.append(f'line {lo}{"" if lo == hi else "–%d" % hi}: {k} {str(v)[:40]!r} not shown')
    return bad, facts
if __name__ == '__main__':
    if sys.argv[1] == '--dir':
        tot = 0; n = fail = 0
        for f in sorted(Path(sys.argv[2]).glob('*.jsonl')):
            g = Path(sys.argv[3]) / (f.stem + '.' + sys.argv[4] + '.svg')
            if not g.exists() or b'<svg' not in g.read_bytes(): print(f.stem, 'NO PICTURE'); fail += 1; continue
            b, k = check(f, g); n += 1; tot += k; fail += bool(b)
            if b: print(f.stem, len(b), 'differences:', '; '.join(b[:4]))
        print(f'{n} pictures, {tot} facts compared, {fail} records not fully shown')
    else:
        b, k = check(sys.argv[1], sys.argv[2]); print(k, 'facts;', '\n'.join(b) or 'agrees'); sys.exit(bool(b))
