"""Drawn programs, one.py against the evaluator image: every check (site, visit, values, calls, growth), end, peak, pair paid.
compare.py IMAGE FROM TO [fault]   Grants: ample, L = peak, peak - 1, two drawn short sets, three planned stops (each also again with L = its peak)."""
import sys, time, random, collections, lang, one, image
def main():
    img, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fault = sys.argv[4] if len(sys.argv) > 4 else None
    c = collections.Counter(); diff = 0; again = collections.Counter()
    t = time.time()
    for seed in range(lo, hi):
        if time.time() - t > 55: print('time is up before', seed); break
        r = random.Random(-seed - 1); defs, arg = lang.draw(seed)
        mk = lambda g, sched=None: lang.doc(defs, arg, g, sched, name='s%d' % seed)
        big = {'W': 400, 'C': 10**6, 'L': 10**6}; m = one.Run(mk(big), fault=fault).run(); docs = [mk(big)]
        if m['end'] == 'cap': c['too long'] += 1; continue
        docs += [mk({**big, 'L': m['peak']}), mk({**big, 'L': m['peak'] - 1})]
        W, C = m['paid']; docs += [mk({'W': r.randint(0, W + 1), 'C': r.randint(0, C + 1), 'L': r.randint(0, m['peak'] + 1)}) for _ in range(2)]
        docs += [mk({'W': r.randint(0, W), 'C': r.randint(0, C), 'L': 10**6})]
        if m['checks']:
            for after in ('before-quote', 'hold', 'commit'):
                s, v = r.choice(m['checks'])[:2]; d, x = s.split('.', 1)
                docs.append(mk(big, {'selection': [d, x, v], 'after': after, 'cause': 'planned'}))
        for i, doc in enumerate(docs):
            a = one.Run(doc, fault=fault).run(); b = image.run(img, doc)
            if b['end'] == 'refused': c['refused: ' + b['why'][:60]] += 1; break
            c['runs'] += 1; c['end ' + a['end']] += 1; c['checks'] += len(a['checks'])
            if (a['checks'], a['end'], a['peak'], a['paid']) != (b['checks'], b['end'], b['peak'], b['paid']):
                diff += 1
                if diff < 4: print('DIFFERENT', seed, i, a['end'], b['end'], a['peak'], b['peak'], [p for p in zip(a['checks'], b['checks']) if p[0] != p[1]][:1])
            if a['end'] == 'planned':                     # with L = its peak the same end, with one less a live stop
                doc['grant']['L'] = b['peak']; e = image.run(img, doc); again[doc['context']['schedule']['after'], (e['end'], e['peak']) == (b['end'], b['peak'])] += 1
    print('differences', diff, dict(sorted(c.items())), {'%s same again %s' % k: v for k, v in again.items()})
one.deep(main)
