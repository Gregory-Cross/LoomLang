"""Plants one change at a time in ops.py and counts the questions, the steps and the old runs that notice it.
usage: python3 faults.py DRAFT-CASES.tsv READER-QUESTIONS.tsv FOLDER-OF-EDITION-4'S-SET"""
import subprocess, sys
import ops, questions, steps

FAULTS = {
    'sub-goes-below': 'sub gives x-y also below 0',
    'sign-and-size': 'a negative number is kept as its size: -8 has 4 digits',
    'order-by-place': 'compare looks at the places and not at the marks',
    'product-signs-free': 'the two rows of additions of a product with a negative factor are not paid',
    'remainder-follows-divisor': '7 by -2 leaves -1, as in Python',
    'cut-toward-zero': '-7 by 2 gives -3 and -1, as in C',
    'pair-swapped': 'the remainder stands before the quotient',
    'round-per-dividend-digit': 'one round for each digit of the dividend, as in the draft',
    'digits-of-the-size': 'and, or, xor take the digits of the sizes and drop the sign',
    'shift-back-ignored': 'shl by -k still goes to the left',
    'shift-right-to-zero': '-7 shifted right by 1 gives -3',
    'get-counts-from-the-end': 'get(t, -1) is the last item, as in Python'}

if __name__ == '__main__':
    good = questions.table(*sys.argv[1:3])
    pairs = [(op, x, y) for op in ops.OPS if op != 'compare' for x in range(-9, 10) for y in range(-9, 10) if op != 'divmod' or y]
    print('change', 'questions that notice', 'of these the draft\'s and the reader\'s', 'first', 'pairs of numbers whose steps disagree', 'what it is', sep='\t')
    least = None
    for f, words in [(None, 'nothing planted')] + list(FAULTS.items()):
        hit = []
        ops.FAULT = f
        for (id, op, v, grant, asked), g in zip(questions.load(*sys.argv[1:3]), good):
            try: a = questions.answer(op, v, grant)
            except Exception as e: a = (repr(e),)
            if a != g[4:8]: hit.append(id)
        st = 0
        for p in pairs:
            try: st += bool(steps.check(*p))
            except Exception: st += 1
        ops.FAULT = None
        print(f or '(none)', len(hit), sum(i[0] != 'N' for i in hit), ' '.join(hit[:3]) or '-', st, words, sep='\t')
        if f and not hit: sys.exit('NOT NOTICED: ' + f)
        if not f and hit: sys.exit('the questions notice what is not there')
