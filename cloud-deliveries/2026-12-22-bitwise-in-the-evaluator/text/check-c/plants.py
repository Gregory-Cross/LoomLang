"""Faults planted in a4_nat.c, one at a time, against the --quick corpus. Run: python3 -B plants.py SCRATCH_FOLDER

Each plant is one replacement of a text that occurs exactly once, built with gcc's address and undefined-behaviour checkers. Shown: the first
question that notices it (family, and the field of the answer that differs), and in how many questions the answers differ. A plant that nothing
notices ends the run with 1, unless PROVED holds the proof that it changes nothing.
"""
from multiprocessing import Pool
from pathlib import Path
import sys

import build
import judge

PLANTS = [
    # prices
    ("funded price: K one less", "K=a-b+1;", "K=a-b;"),
    ("funded price: K one more", "K=a-b+1;", "K=a-b+2;"),
    ("funded price: B without its extra cell", "const size_t B=b+1,", "const size_t B=b,"),
    ("funded price: one pass loads nothing", "gamma=2*B+2*K", "gamma=B+2*K"),
    ("funded price: no subtraction paid", "2*K*(3*B+1)", "2*K*(2*B+1)"),
    ("funded price: the quotient digit is free", "2*K*(3*B+1)", "2*K*(3*B)"),
    ("funded price: the remainder is visited once", "+2*b+3;", "+b+3;"),
    ("funded price: the tuple is free", "+2*b+3;", "+2*b;"),
    ("funded price: the first draft's schedule", "gamma=2*B+2*K*(3*B+1)+2*b+3;", "gamma+=8*a*B;"),
    ("funded price: T without the B cells", "T+=B;", ""),
    ("funded price: the set starts at 4", "lo=b==1 ? a+4 : 5;", "lo=b==1 ? a+4 : 4;"),
    ("funded price: guard left out", "if (K>SIZE_MAX/8/B) return A4_CAPACITY;", ""),
    ("funded price: guard twice as wide", "K>SIZE_MAX/8/B", "K>SIZE_MAX/4/B"),
    ("funded price: guard one off", "K>SIZE_MAX/8/B", "K>=SIZE_MAX/8/B"),
    ("mul price: guard left out", "if (a>SIZE_MAX/4/b) return A4_CAPACITY;", ""),
    ("mul price: guard twice as wide", "a>SIZE_MAX/4/b", "a>SIZE_MAX/2/b"),
    ("mul price: each pair of digits paid once", "gamma=2*(a*b+R);", "gamma=a*b+2*R;"),
    ("mul price: a factor 0 forgotten", "if (least==1) { lo=1; hi=m; }", "if (least==1) { lo=m; hi=m; }"),
    ("price: common guard twice as wide", "m>SIZE_MAX/64", "m>SIZE_MAX/32"),
    ("short row: equal widths taken for short", "if (a<b) { row=A4_SHORT;", "if (a<=b) { row=A4_SHORT;"),
    ("zero row: gamma 2", "R=3; T=0; gamma=1;", "R=3; T=0; gamma=2;"),
    ("zero row: taken for any width-one divisor", "if (zero) {", "if (b==1) {"),
    ("shl price: certificate one width early", "b>=2 && b-2>=grant", "b>=2 && b-1>=grant"),
    ("shl price: certificate one width late", "b>=2 && b-2>=grant", "b>=3 && b-3>=grant"),
    ("shl price: limit of b one too large", "b>digits-2", "b>digits-1"),
    ("shr price: bypass one width early", "bool gone=b>width(a);", "bool gone=b>=width(a);"),
    ("and price: reserves the longer operand", "R=least; gamma=2*(m+1);", "R=m; gamma=2*(m+1);"),
    ("xor price: equal widths keep the top digit", "hi=a!=b ? m : a>1 ? a-1 : 1;", "hi=m;"),
    # values and widths
    ("mul: carries out of 64 digits lost", "high+=low<v;", ""),
    ("mul: high part dropped at the next column", "low=low>>32|high<<32;", "low=low>>32;"),
    ("mul: a column misses its last product", "k+1 : x->count; /*", "k+1 : x->count-1; /*"),
    ("mul: a wrong destination passes", "if (left || top!=z->count-1 || (zero ? z->count!=1 : z->count<x->count+y->count-1)) return false;", "(void)zero; (void)left;"),
    ("bits: the scan stops at word 1", "&& i) --i;\n    size_t c", "&& i>1) --i;\n    size_t c"),
    ("bits: reads the shorter operand, which the widths settle", "if (op!=A4_AND && q->a!=q->b)", "if (false)"),
    ("bits: emission past the shorter operand", "apply(op,padded(x,i),padded(y,i));\n    if", "apply(op,word(x,i),word(y,i));\n    if"),
    ("bits: emission looks one word above its columns", "    if (32*(z->count-1)+width(z->limbs[z->count-1])!=c) return false;", "    if (32*(z->count-1)+width(z->limbs[z->count-1])!=c || (apply(op,padded(x,z->count),padded(y,z->count)) && c==0)) return false;"),
    ("bits: destination not held against c", "|| z->count!=(c-1)/32+1) return false;\n    for (size_t i=0;i<z->count;++i) z->", ") return false;\n    for (size_t i=0;i<z->count;++i) z->"),
    ("bits: width of the result not checked", "if (32*(z->count-1)+width(z->limbs[z->count-1])!=c) return false;", ""),
    ("shl: a zero gets the width of its amount", "if (!word(x,0)) return (a4_shift){1,amount,true};", "(void)word(x,0);"),
    ("shl: digits from the word below lost", "|(j>k ? padded(x,j-k-1) : 0);", ";"),
    ("shl: whole words take 33 digits", "size_t k=shift->amount/32;\n    unsigned s=shift->amount%32;\n    for (size_t j=k;", "size_t k=shift->amount/33;\n    unsigned s=shift->amount%32;\n    for (size_t j=k;"),
    ("shl: wrong destination passes", "bool nat_shl(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {\n    if (z->count!=", "bool nat_shl(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {\n    if (0 && z->count!="),
    ("shr: an amount equal to the width leaves a digit", "return amount<q->a ? (a4_shift)", "return amount<=q->a ? (a4_shift)"),
    ("shr: the word above is lost", "(s ? padded(x,j+k+1) : 0)", "0"),
    ("shr: the word above read past the end", "(s ? padded(x,j+k+1) : 0)", "word(x,j+k+1)"),
    ("shr: a word above taken for a whole-word amount", "(s ? padded(x,j+k+1) : 0)", "padded(x,j+k+1)"),
    ("shr: the amount read on the bypass", "if (q->b>width(q->a)) return (a4_shift){1,0,true};\n    size_t amount=amount_of(n);", "size_t amount=amount_of(n);\n    if (q->b>width(q->a)) return (a4_shift){1,0,true};"),
    ("amount: only its lowest word", "for (size_t i=n->count;i--;) v=v<<16<<16|word(n,i);", "for (size_t i=n->count;i--;) v=word(n,i);"),
    ("divide: no moving up", "while (!(word(y,N-1)<<k>>31)) ++k;", ""),
    ("divide: estimate not tested", "if (r<=UINT32_MAX && g*f>(r<<32|third)) --g;", "(void)f; (void)third; (void)r;"),
    ("divide: estimate tested for r >= B too", "if (r<=UINT32_MAX && g*f>", "if (g*f>"),
    ("divide: test with >=", "g*f>(r<<32|third)", "g*f>=(r<<32|third)"),
    ("divide: capped estimate one less", "? UINT32_MAX : head/e", "? UINT32_MAX-1 : head/e"),
    ("divide: estimate not capped", "s[N-1]==e ? UINT32_MAX : head/e", "head/e"),
    ("divide: third word wrong for two words", "third=N>2 ? s[N-3] : next;", "third=N>2 ? s[N-3] : 0;"),
    ("divide: nothing added back", "if (next<carry) {", "if (false) {"),
    ("divide: added back, the digit stays", "            --g;\n            carry=0;", "            carry=0;"),
    ("divide: borrow lost", "carry=(v>>32)+(old<(uint32_t)v);", "carry=v>>32;"),
    ("divide: remainder's width keeps the k zeros", "32*i+width(s[i])-k : 1;", "32*i+width(s[i]) : 1;"),
    ("divide: quotient's width from its lowest word", "if (g && !*quotient) *quotient=32*j+width(g);\n        if (z && j<z->count) z->limbs[j]=(uint32_t)g;", "if (g) *quotient=32*j+width(g);\n        if (z && j<z->count) z->limbs[j]=(uint32_t)g;"),
    ("divmod: remainder not moved back", "|scratch[i])>>k);", "|scratch[i])>>(k&0));"),
    ("divmod: short row leaves the remainder empty", "for (size_t i=0;i<x->count;++i) remainder->limbs[i]=word(x,i);", ""),
    ("divmod: quotient 0 has width 0", "if (!*quotient) *quotient=1;", ""),
    # refusals
    ("divmod: missing scratch not refused", "|| !scratch ||", "||"),
    ("divmod: missing scratch taken for the short row, as in the draft", "if (row==A4_SHORT) {\n        if (a>=b || ", "if (!scratch) {\n        if ("),
    ("divmod: any row but short taken for funded", "if (row!=A4_FUNDED || ", "if ("),
    ("divmod: short row not held against the widths", "if (a>=b || quotient->count!=1", "if (quotient->count!=1"),
    ("divmod: funded row not held against the widths", "|| a<b || m1_nat_zero(y)", "|| m1_nat_zero(y)"),
    ("divmod: wrong destinations pass, funded", "    if (quotient->count!=(q ? (q-1)/32+1 : 1) || remainder->count!=(r-1)/32+1) return false;\n", ""),
    ("divmod: wrong remainder passes, short", "quotient->count!=1 || remainder->count!=x->count", "quotient->count!=1 || remainder->count<x->count"),
    # ranges
    ("ranges: mul's emission leaves out operand 2", "    a4_reads(ctx,2,0,zero ? 0 : b-1,A4_COLUMN);\n    return true;", "    return true;"),
    ("ranges: a zero product tells the whole of operand 2", "a4_reads(ctx,2,0,zero ? 0 : b-1,A4_COLUMN);", "a4_reads(ctx,2,0,b-1,A4_COLUMN);"),
    ("ranges: mul's sizing from the top down", "a4_reads(ctx,1,0,q->a-1,A4_COLUMN);", "a4_reads(ctx,1,q->a-1,0,A4_COLUMN);"),
    ("ranges: the subtraction left out", "if (subtracted) a4_reads(ctx,2,0,b-1,A4_SUBTRACT);", ""),
    ("ranges: a subtraction for the quotient 0", "if (subtracted) a4_reads", "a4_reads"),
    ("ranges: the subtraction downwards", "a4_reads(ctx,2,0,b-1,A4_SUBTRACT)", "a4_reads(ctx,2,b-1,0,A4_SUBTRACT)"),
    ("ranges: compare told before the dividend", "    a4_reads(ctx,1,a-1,0,A4_DIVIDEND);\n    a4_reads(ctx,2,b-1,0,A4_COMPARE);", "    a4_reads(ctx,2,b-1,0,A4_COMPARE);\n    a4_reads(ctx,1,a-1,0,A4_DIVIDEND);"),
    ("ranges: the funded emission tells nothing", "    divided(ctx,a,b,q!=0);\n", ""),
    ("ranges: the short emission tells nothing", "        a4_reads(ctx,1,a-1,0,A4_REMAINDER);\n", ""),
    ("ranges: the short emission calls it the dividend", "a4_reads(ctx,1,a-1,0,A4_REMAINDER)", "a4_reads(ctx,1,a-1,0,A4_DIVIDEND)"),
    ("ranges: no zero test told", "        a4_reads(ctx,1,0,0,A4_ZERO_TEST);\n", ""),
    ("ranges: shl's amount upwards", "a4_reads(ctx,2,q->b-1,0,A4_AMOUNT);\n    if (q->a==1)", "a4_reads(ctx,2,0,q->b-1,A4_AMOUNT);\n    if (q->a==1)"),
    ("ranges: shl's copy to the width of the result", "a4_reads(ctx,1,0,shift->width-shift->amount-1,A4_COPY)", "a4_reads(ctx,1,0,shift->width-1,A4_COPY)"),
    ("ranges: shr's copy starts at 0", "a4_reads(ctx,1,shift->amount,shift->amount+shift->width-1,A4_COPY)", "a4_reads(ctx,1,0,shift->amount+shift->width-1,A4_COPY)"),
    ("ranges: a sizing scan told down to column 0", "a4_reads(ctx,k,own-1,c-1,A4_COLUMN)", "a4_reads(ctx,k,own-1,0,A4_COLUMN)"),
    ("ranges: a scan of an operand below the last column", "if (own>=c) a4_reads", "a4_reads"),
    ("ranges: a bitwise emission told to the operand's own width", "a4_reads(ctx,k,0,(c<own[k-1] ? c : own[k-1])-1,A4_COLUMN)", "a4_reads(ctx,k,0,own[k-1]-1,A4_COLUMN)"),
    ("ranges: told before the refusal", "    size_t top,a,b;\n    uint32_t digit;\n", "    size_t top,a,b;\n    uint32_t digit;\n    a4_reads(ctx,1,0,0,A4_COLUMN);\n"),
]
# name: proof that the plant changes nothing
PROVED = {
    "bits: destination not held against c":
        "a destination has n >= 1 words, and the next check asks 32(n-1)+width(top word) = c, where 1 <= width <= 32. So c-1 lies in 32(n-1)..32n-1, "
        "which is n = (c-1)/32+1. The left-out check only refuses earlier",
    "shr: a word above taken for a whole-word amount":
        "for s = 0 the pair is shifted by 0 and only its low word is kept, which is word j+k. The word above is taken in vain, and for the last j "
        "it has the index (a-1)/32+1 = count, where padded takes none. So the words touched are the same too",
}


def plant(job):
    k, folder, others = job
    name, old, new = PLANTS[k]
    text = (build.NEW / "a4_nat.c").read_text()
    if text.count(old) != 1:
        return name, "BAD PLANT, the text occurs %d times" % text.count(old), 0
    driver = build.program(Path(folder) / ("plant-%02d" % k), build.ADDRESS, others, text.replace(old, new))
    corpus = CORPUS
    first, n = None, 0
    todo = corpus
    got, end = build.ask(driver, [t[1] for t in todo], 10)
    for t, g in zip(todo, got):
        field = judge.differs(t[1], g, t[2])
        if field:
            first, n = first or t[0] + ": " + field, n + 1
    if end:
        where = todo[min(len(got), len(todo) - 1)][0]
        first = first or where + ": " + end
        return name, first, "%d, then %s" % (n, end)
    return name, first, n


if __name__ == "__main__":
    CORPUS, _ = judge.corpus(64, True)
    folder = Path(sys.argv[1])
    others = build.objects(folder / "others", build.ADDRESS)
    driver = build.program(folder / "unplanted", build.ADDRESS, others)
    got, end = build.ask(driver, [t[1] for t in CORPUS])
    assert not end and len(got) == len(CORPUS) and not any(judge.differs(t[1], g, t[2]) for t, g in zip(CORPUS, got)), "the text without a plant must agree"
    with Pool(4) as pool:                                                    # the workers inherit CORPUS
        rows = pool.map(plant, [(k, folder, others) for k in range(len(PLANTS))], chunksize=1)
    print("Without a plant: %d questions, all agree.\n" % len(CORPUS))
    missed = 0
    for name, first, n in rows:
        bad = first is None and name not in PROVED or (first or "").startswith("BAD")
        missed += bad
        print("%-66s %s" % (name, "%s (differs in %s)" % (first, n) if first else "equivalent: " + PROVED[name] if name in PROVED else "NOT NOTICED"))
    print("\n%d plants, %d noticed, %d proved to change nothing, %d missed" % (len(rows), sum(bool(r[1]) for r in rows) - sum((r[1] or "").startswith("BAD") for r in rows), sum(r[1] is None and r[0] in PROVED for r in rows), missed))
    sys.exit(missed > 0)
