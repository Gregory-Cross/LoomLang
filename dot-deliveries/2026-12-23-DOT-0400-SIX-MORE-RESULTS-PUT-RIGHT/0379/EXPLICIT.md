# Explicit site-lines experiment (0374)
One line per written site, not one per dynamic event. Each expression names child sites; each reached expression pays its own price, not cached. No implied reads. Entry is 1/0. A constant declaration or name in the external start does not pay.
    entry main
    def main(x) root sum
      a = read main.x
      b = literal one
      sum = add(a,b)
    end
read and literal each cost1/0; add/sub/compare and constructors/call/get/length exactly as PRICE-CRIB. let and choose are structural. Children evaluated left to right. Only chosen continuation runs; each reached repeated primitive child pays. Names of sites are not cached values. Qualified local names: d.x parameter; d.l let binder; d.s.b0 first written case branch; d.r0.v first rule variable. 
    t = tuple(a,b)
    g = get(t,j)
    n = length(t)
    k = make(option,1,t)
    l = let(g,body)
    r = choose(c,order,0:lo,1:eq,2:hi,else:-)
    answer = call helper(a,b)
The explicit ordinary self-call is call down(a); an optional again(a) spelling in 0374 is one self-tail call, permitted only in whole-result position; no extra loop tariff. 
    def f(p) rules
      rule con(option,1,var(v)) -> found
      rule var(w) -> fallback
      found = read f.r0.v
      fallback = read f.r1.w
    end
Rule selection is structural; only matched body runs. Pool and allowances external. Unusual names use the shared %hex UTF-8 rule; legacy JSON quoting is accepted by EXPLICIT. Inverse writes all written names, including local bindings. This is extracted from bound 0374 NOTATION.md for the shared task, not changed semantics. Full price crib shared across all displays. No new compiler or adopted syntax.

Corrected R1 name rule: read NAME-RULE.md. The writer emits a safe non-keyword ASCII atom or % plus lower-case hex UTF-8, empty %; no normalization. COMPACT and NESTED now emit an order row after each definition header with every site ID in original written order. The reader checks that this row is a bijection and restores that order; old hand-written texts without it still parse in traversal order. Schema-shape errors refuse with a JSON path or text locus before output instead of dropping fields; graph-only semantic admission remains separate. No claim of handling arbitrary size outside its explicit capacity/time/memory bounds.
