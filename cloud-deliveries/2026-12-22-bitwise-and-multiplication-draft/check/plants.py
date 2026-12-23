"""Faults planted in a4_nat.c, one at a time. Each must be noticed. Run: python3 -B plants.py FOLDER

`noticed by` is the first family of compare_with_python.py --quick that differs, or the sanitizer. A plant that nothing notices ends the run with 1.
"""
from multiprocessing import Pool
from pathlib import Path
import sys

import build
import compare_with_python as compare

compare.PATIENCE = 4  # an unplanted batch of --quick takes well under a second
PLANTS = [
    ("price: mul reserves one digit less", "R=a+b; T=8*p;", "R=a+b-1; T=8*p;"),
    ("price: mul pays each pair of digits once", "gamma=2*(a*b+R);", "gamma=a*b+2*R;"),
    ("price: mul forgets that a factor may be 0", "if (least==1) { lo=1; hi=m; }", "if (least==1) { lo=m; hi=m; }"),
    ("price: a product of widths may wrap", "if (a>SIZE_MAX/16/b) return A4_CAPACITY;", ""),
    ("price: the short division holds b+1 cells", "gamma=2*R;\n        if (a<b) {", "gamma=2*R;\n        if (a<=b) {"),
    ("price: the certificate starts one digit early", "b>=2 && b-2>=grant", "b>=2 && b-1>=grant"),
    ("price: the certificate starts one digit late", "b>=2 && b-2>=grant", "b>=3 && b-3>=grant"),
    ("price: shr takes the bypass one digit early", "bool gone=b>width(a);", "bool gone=b>=width(a);"),
    ("price: xor of equal widths keeps the top digit", "hi=a!=b ? m : a>1 ? a-1 : 1;", "hi=m;"),
    ("price: and reserves the longer operand", "R=least; gamma=2*(m+1);", "R=m; gamma=2*(m+1);"),
    ("mul: the carries out of 64 bits are lost", "high+=low<v;", ""),
    ("mul: the high carry is dropped at the next column", "low=low>>32|high<<32;", "low=low>>32;"),
    ("mul: a column misses its last product", "size_t end=k<x->count ? k+1 : x->count;", "size_t end=k<x->count ? k+1 : x->count-1;"),
    ("mul: a wrong destination passes", "return !left && top==z->count-1 && (zero ? z->count==1 : z->count>=x->count+y->count-1);", "return true+0*(left+zero);"),
    ("bits: the shorter operand is read although its header settles it", "if (op!=A4_AND && q->a!=q->b) v=word(q->a>q->b ? x : y,i);\n    else while (!(v=apply(op,word(x,i),word(y,i))) && i) --i;", "while (!(v=apply(op,padded(x,i),padded(y,i))) && i) --i;"),
    ("bits: the scan stops at the second word", "&& i) --i;\n    size_t c", "&& i>1) --i;\n    size_t c"),
    ("bits: the emission reads past the shorter operand", "z->limbs[i]=apply(op,padded(x,i),padded(y,i));", "z->limbs[i]=apply(op,word(x,i),word(y,i));"),
    ("bits: a lost word above the destination passes", "if (apply(op,padded(x,i),padded(y,i))) return false;", "(void)i;"),
    ("shl: zero gets the width of its amount", "if (!word(x,0)) return (a4_shift){1,amount,true};", "(void)word(x,0);"),
    ("shl: the digits from the word below are lost", "|(j>k ? padded(x,j-k-1) : 0);", ";(void)0;"),
    ("shl: the amount keeps its low 16 digits", "v=v<<16<<16|word(n,i);", "v=v<<16<<16|(word(n,i)&0xffff);"),
    ("shr: an amount equal to the width leaves a digit", "return amount<q->a ? (a4_shift)", "return amount<=q->a ? (a4_shift)"),
    ("shr: the neighbour is read past the end", "(s ? padded(x,j+k+1) : 0)", "word(x,j+k+1)"),
    ("shr: the amount is read on the bypass", "    if (q->b>width(q->a)) return (a4_shift){1,0,true};\n    size_t amount=amount_of(n);", "    size_t amount=amount_of(n);\n    if (q->b>width(q->a)) return (a4_shift){1,0,true};"),
    ("divide: no normalization", "while (!(word(y,N-1)<<k>>31)) ++k;", ""),
    ("divide: the estimate is not corrected", "if (r<=UINT32_MAX && g*f>(r<<32|third)) --g;", "(void)f; (void)third; (void)r;"),
    ("divide: the correction is asked past B too", "if (r<=UINT32_MAX && g*f>", "if (g*f>"),
    ("divide: the correction is asked with >=", "g*f>(r<<32|third)", "g*f>=(r<<32|third)"),
    ("divide: the estimate at equal top words", "uint64_t g=s[N-1]==e ? UINT32_MAX : head/e", "uint64_t g=s[N-1]==e ? UINT32_MAX-1 : head/e"),
    ("divide: nothing is added back", "if (next<carry) {", "if (false) {"),
    ("divide: added back, but the digit stays", "            --g;\n            carry=0;", "            carry=0;"),
    ("divide: a borrow is lost", "carry=(v>>32)+(old<(uint32_t)v);", "carry=v>>32;"),
    ("divide: the third word is always the incoming one", "third=N>2 ? s[N-3] : next;", "third=next;"),
    ("divide: the remainder keeps the k zeros", "32*i+width(s[i])-k : 1;", "32*i+width(s[i]) : 1;"),
    ("divide: the scratch is one word too long", "size_t i=N-1;\n    while (i && !s[i]) --i;", "size_t i=N;\n    while (i && !s[i]) --i;"),
    ("divmod: the short row leaves its remainder empty", "for (size_t i=0;i<x->count;++i) remainder->limbs[i]=word(x,i);", ""),
    ("divmod: the remainder is not moved back", "|scratch[i])>>k);", "|scratch[i])>>(k&0));"),
]


def plant(job):
    folder, k = job
    name, old, new = PLANTS[k]
    flags = [*build.SANITIZE, "-Wno-error", "-Wno-unused-parameter"]
    try:
        compare.run(build.build(Path(folder) / ("plant-%02d" % k), "gcc", flags, [(old, new)]), True, lambda text: None)
    except AssertionError as e:
        text = str(e)
        return name, "sanitizer: " + text.split("AddressSanitizer: ")[1].split()[0] + ", " + text.split(":")[0] if "AddressSanitizer" in text else text.split("\n")[0].split(":")[0].replace("('", "").split("',")[0]
    return name, None


if __name__ == "__main__":
    with Pool(4) as pool:
        rows = pool.map(plant, [(sys.argv[1], k) for k in range(len(PLANTS))], chunksize=1)
    for name, by in rows:
        print("%-68s %s" % (name, by or "NOT NOTICED"))
    missed = sum(by is None for _, by in rows)
    print(len(rows) - missed, "of", len(rows), "noticed")
    sys.exit(missed > 0)
