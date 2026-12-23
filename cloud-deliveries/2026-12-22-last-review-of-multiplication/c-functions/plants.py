"""Plants one fault at a time into a copy of a4_nat.c and sees the harness notice it. usage: plants.py SOURCES M1 BUILD"""
import subprocess, sys, os
src, m1, build = sys.argv[1:4]; here = os.path.dirname(os.path.abspath(__file__))
text = open(src + "/a4_nat.c").read()
F = [
 ("price: limit of mul one too high", "if (a>SIZE_MAX/4/b)", "if (a>SIZE_MAX/4/b+1)"),
 ("price: limit of mul one too low", "if (a>SIZE_MAX/4/b)", "if (a>=SIZE_MAX/4/b)"),
 ("price: limit of division, >= for >", "if (K>SIZE_MAX/8/B)", "if (K>=SIZE_MAX/8/B)"),
 ("price: limit of division missing, w wraps", "if (K>SIZE_MAX/8/B) return A4_CAPACITY;", ""),
 ("price: common limit one too low", "if (m>SIZE_MAX/64)", "if (m>=SIZE_MAX/64)"),
 ("price: shl amount width one too wide", "if (b>digits-2)", "if (b>digits-1)"),
 ("price: certificate one width too early", "b>=2 && b-2>=grant", "b>=1 && b-1>=grant"),
 ("price: funded gamma of the old schedule", "gamma=2*B+2*K*(3*B+1)+2*b+3", "gamma=2*B+2*a*(3*B+1)+2*b+3"),
 ("price: far shr decided one width late", "bool gone=b>width(a)", "bool gone=b>width(a)+1"),
 ("price: xor set too wide at a=b", "hi=a!=b ? m : a>1 ? a-1 : 1", "hi=m"),
 ("mul: carry count lost", "high+=low<v;", ""),
 ("mul: carry's high part lost", "low=low>>32|high<<32;", "low=low>>32;"),
 ("mul size: width one too small", "return 32*top+width(digit);", "return 32*top+width(digit)-(top>0);"),
 ("bits size: start one word lower", "i=(top-1)/32;", "i=(top-1)/32-(top>33 && top%32==1);"),
 ("bits: range ends one digit high", "a4_reads(ctx,k,own-1,c-1,A4_COLUMN)", "a4_reads(ctx,k,own-1,c,A4_COLUMN)"),
 ("bits emission: reads a word above the result", "    if (32*(z->count-1)+width(z->limbs[z->count-1])!=c) return false;", "    if (padded(x,z->count)==1u && padded(y,z->count)==7u) return false;\n    if (32*(z->count-1)+width(z->limbs[z->count-1])!=c) return false;"),
 ("shl: zero test missing", "if (!word(x,0)) return", "if (word(x,0)==77) return"),
 ("shl: wrong word mask", "unsigned s=shift->amount%32;\n    for (size_t j=k;", "unsigned s=shift->amount%31;\n    for (size_t j=k;"),
 ("shr: word above not taken", "(s ? padded(x,j+k+1) : 0)", "0"),
 ("shr size: <= for <", "return amount<q->a ?", "return amount<=q->a ?"),
 ("shr: digits below the amount kept", "z->limbs[j]=(uint32_t)(pair>>s);", "z->limbs[j]=(uint32_t)(pair>>s)|(j==0 && s && (word(x,k)&1u));"),
 ("div: no add-back", "if (next<carry) {", "if (0) {"),
 ("div: estimate not corrected", "if (r<=UINT32_MAX && g*f>(r<<32|third)) --g;", ""),
 ("div: estimate at t = e not capped", "s[N-1]==e ? UINT32_MAX : head/e", "head/e"),
 ("div: remainder not moved back", "*remainder=s[i] ? 32*i+width(s[i])-k : 1;", "*remainder=32*i+width(s[i]);"),
 ("div: divisor not normalised by the top digit", "while (!(word(y,N-1)<<k>>31)) ++k;", "while (k<31 && !(word(y,N-1)<<k>>30)) ++k;"),
 ("div: subtract told always", "divided(ctx,q->a,q->b,*quotient!=0);", "divided(ctx,q->a,q->b,true);"),
 ("div: one-word quotient width from the last digit", "if (g && !*quotient) *quotient=32*j+width(g);\n            if", "if (g) *quotient=32*j+width(g);\n            if"),
 ("div short: remainder without its top word", "for (size_t i=0;i<x->count;++i) remainder", "for (size_t i=0;i+1<x->count||!i;++i) remainder"),
 ("div: missing scratch accepted as short", "if (row!=A4_FUNDED || !scratch || a<b || m1_nat_zero(y)) return false;", "if (row!=A4_FUNDED || !scratch || a<b || m1_nat_zero(y)) return row==A4_FUNDED && !scratch;"),
]
missed = 0
for name, old, new in F:
    if text.count(old) != 1: print("NOT PLANTED", name, text.count(old)); missed += 1; continue
    open(build + "/p.c", "w").write(text.replace(old, new))
    c = subprocess.run(["gcc", "-std=c11", "-O1", "-g", "-w", "-fsanitize=address,undefined", "-DA4_WATCH", "-I" + src, "-I" + m1, here + "/driver.c", build + "/p.c", m1 + "/m1_nat.c", "-o", build + "/p"], capture_output=True, text=True)
    if c.returncode: print("DOES NOT COMPILE", name, c.stderr[:300]); missed += 1; continue
    try: r = subprocess.run([sys.executable, "-B", here + "/oracle.py", build + "/p", "64", "quick"], capture_output=True, text=True, timeout=200)
    except subprocess.TimeoutExpired: print("noticed (does not end)  ", name); continue
    first = next((l for l in r.stdout.split("\n") if l.startswith(("DIFF", "UNEXP", "EXIT"))), "")
    if r.returncode and not first: first = "no answer to compare: " + (r.stderr.strip().split("\n")[-1] or "stopped")
    print("noticed" if r.returncode else "MISSED ", "", name, "|", first[:150]); missed += not r.returncode
print("planted %d, missed %d" % (len(F), missed)); sys.exit(1 if missed else 0)
