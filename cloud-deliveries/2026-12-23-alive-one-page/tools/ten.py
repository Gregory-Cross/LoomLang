"""The ten programs of TEN.md under every rule, and in the evaluator image if one is named: ten.py [IMAGE]"""
import sys, one, lang, image
rows = [('call', 'scope'), ('path', 'scope'), ('one', 'scope'), ('max', 'scope'), ('call', 'last'), ('path', 'last')]
HAND = dict(P1=7, P2=15, P3=11, P4=16, P5=18, P6=12, P7=14, P8=13, P9=11, P10=29)          # frozen in TEN.md, rule path/scope
def main():
    print('%-4s' % '', *['%11s' % '/'.join(r) for r in rows], '%6s' % 'hand', *(['%6s' % 'image'] if sys.argv[1:] else []))
    for n, (defs, arg) in lang.TEN.items():
        doc = lang.doc(defs, arg, {'W': 10**6, 'C': 10**6, 'L': 10**6}); p = [one.Run(doc, *r).run()['peak'] for r in rows]
        im = [image.run(sys.argv[1], doc)['peak']] if sys.argv[1:] else []
        print('%-4s' % n, *['%11d' % q for q in p], '%6d' % HAND[n], *['%6d' % i for i in im], '' if p[1] == HAND[n] and im in ([], [p[0]]) else 'DIFFERS')
one.deep(main)
