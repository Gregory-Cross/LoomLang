"""Plants one fault at a time in a copy of a4_nat.c and shows that compare.py's checks see it. Run: python3 plants.py [FOLDER], as compare.py.

Each fault changes an answer, a price, a set, a range or an exact check. None can make an index leave its room, so faults that would,
such as told shr widths over the true one, or no test for a NULL scratch, are not planted. Each old text must occur exactly once.
"""
import pathlib, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from compare import Different, build, fetch, once, whole

PLANTS = [  # name, old text, new text
    ("mul: carry over 2^64 of a column lost", "high+=low<v;", "high+=0*(low<v);"),
    ("mul: high part of the carry lost", "low=low>>32|high<<32;", "low=low>>32;"),
    ("mul: size one too small", "return 32*top+width(digit);", "return 32*top+width(digit>>1);"),
    ("mul: words beyond a short destination ignored", "if (left || top!=z->count-1", "if (top!=z->count-1"),
    ("mul: range of x whole though y is 0", "a4_reads(ctx,1,0,zero ? 0 : a-1,A4_COLUMN);", "a4_reads(ctx,1,0,a-1,A4_COLUMN);"),
    ("div: no first correction", "if (r<=UINT32_MAX && g*f>(r<<32|third)) --g;", "(void)f; (void)r; (void)third;"),
    ("div: first correction also for r >= B", "if (r<=UINT32_MAX && g*f", "if (g*f"),
    ("div: first test with >= for >", "g*f>(r<<32|third)", "g*f>=(r<<32|third)"),
    ("div: third word taken as 0", "third=N>2 ? s[N-3] : next;", "third=0;"),
    ("div: guess not capped", "s[N-1]==e ? UINT32_MAX : head/e", "head/e"),
    ("div: no adding back", "if (next<carry) {", "if (next<carry && !carry) {"),
    ("div: added back, digit not lowered", "if (next<carry) {\n            --g;", "if (next<carry) {"),
    ("div: carry lost while adding back", "carry+=(uint64_t)s[i]+moved(y,i,k);", "carry=(uint64_t)s[i]+moved(y,i,k);"),
    ("div: borrow lost", "carry=(v>>32)+(old<(uint32_t)v);", "carry=v>>32;"),
    ("div: width of the remainder without -k", "32*i+width(s[i])-k : 1", "32*i+width(s[i]) : 1"),
    ("div: any row taken as funded", "if (row!=A4_FUNDED || !scratch", "if (!scratch"),
    ("div: words of the quotient not checked", "quotient->count!=(q ? (q-1)/32+1 : 1) || ", ""),
    ("div: SUBTRACT told for quotient 0", "    if (subtracted) a4", "    if (subtracted || a) a4"),
    ("div: COMPARE range ends at 1", "a4_reads(ctx,2,b-1,0,A4_COMPARE);", "a4_reads(ctx,2,b-1,1,A4_COMPARE);"),
    ("shl: mark not held against x", "shift->zero!=m1_nat_zero(x) || ", ""),
    ("shl: width not held against a+n", "shift->width<a || shift->width-a!=shift->amount", "shift->width<a"),
    ("shl: digits of the lower word lost", "(j>k ? padded(x,j-k-1) : 0)", "0"),
    ("shl: zero not noticed", "if (!word(x,0)) return", "if (word(x,0)>1) return"),
    ("amount: only its lowest word", "v=v<<16<<16|word(n,i);", "v=word(n,i);"),
    ("shr: mark not held against the amount", "shift->zero!=(shift->amount>=a) || ", ""),
    ("shr: smaller widths let through", "shift->width!=(shift->zero", "shift->width>(shift->zero"),
    ("shr: far row stores amount 0", "return (a4_shift){1,q->a,true};", "return (a4_shift){1,0,true};"),
    ("shr: far one width too early", "if (q->b>width(q->a))", "if (q->b>=width(q->a))"),
    ("shr: digits of the upper word lost", "(s ? padded(x,j+k+1) : 0)", "0"),
    ("shr: COPY range one too long", "shift->amount+shift->width-1,A4_COPY", "shift->amount+shift->width,A4_COPY"),
    ("shr: upper word also taken for s = 0", "(s ? padded(x,j+k+1) : 0)", "padded(x,j+k+1)"),
    ("bits: no range at own = c", "if (own>=c)", "if (own>c)"),
    ("bits: told width not checked", "32*(z->count-1)+width(top)!=c || (z->count>1 && !top)", "0"),
    ("bits: a highest word 0 beside others", " || (z->count>1 && !top)", ""),
    ("price: funded gamma one less", "+2*b+3;", "+2*b+2;"),
    ("price: bits gamma one less", "#define A4_BIT_STEPS(m,R) ((R)+1)", "#define A4_BIT_STEPS(m,R) (R)"),
    ("price: shr far border one off", "bool gone=b>width(a);", "bool gone=b>=width(a);"),
    ("price: S of mul without a+b-1", "lo=R-1; hi=R;", "lo=R; hi=R;"),
    ("price: S of xor up to a", "a>1 ? a-1 : 1;", "a;"),
    ("price: form of and, a = b", "        if (a==b) form=A4_PAIR; /*", "        /*"),
    ("price: form of or", "lo=hi=m;\n        form=A4_PAIR;", "lo=hi=m;"),
    ("price: form of xor, a != b", "        if (a!=b) form=A4_PAIR;\n", ""),
    ("price: certified one width late", "b-2>=grant", "b-2>grant"),
    ("price: limit of mul one off", "a>SIZE_MAX/4/b", "a>=SIZE_MAX/4/b"),
    ("price: limit of funded one off", "K>SIZE_MAX/8/B", "K>=SIZE_MAX/8/B"),
    ("price: limit of shl one off", "b>digits-2", "b>digits-3"),
    ("price: limit M/64 one off", "m>SIZE_MAX/64", "m>=SIZE_MAX/64"),
]
SAME = {"shr: upper word also taken for s = 0": "changes nothing: for s = 0 the upper word is shifted out of the answer, padded() keeps the index in the\n"
        "           number, and such a word has only digits of x from n+32 on, which are in the reported range"}


def one(tmp, given, number, old, new):
    so = build(tmp, f"p{number}", "-O1", lambda text: once(text, old, new), quiet=True)
    try:
        return None, whole(so, given)[1]
    except Different as e:
        return str(e), None


def main():
    with tempfile.TemporaryDirectory() as tmp:
        given = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else tmp
        if given == tmp:
            fetch(tmp)
        with ProcessPoolExecutor(2) as pool:
            jobs = [pool.submit(one, tmp, given, i, old, new) for i, (_, old, new) in enumerate(PLANTS)]
            seen = 0
            for (name, _, _), job in zip(PLANTS, jobs):
                e = job.result()[0]
                seen += e is not None
                print(f"{'seen    ' if e else 'NOT SEEN'} {name}\n           {e[:230] if e else SAME.get(name, 'not explained')}")
            print(f"\n{len(PLANTS)} plants, {seen} seen, {len(PLANTS) - seen} not seen.")


if __name__ == "__main__":
    main()
