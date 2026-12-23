# E3 — two examples and a final checklist
Submit 01.loom ... 12.loom, each independent, unary main; input arrives separately. Example A: take tuple's first field then return it twice. On [8,9] yields [8,8], not option.1. Length likewise returns a natural directly.
    entry main
    const zero 0
    def main(x) root saved
      t = read x
      i = literal zero
      g = get(t,i)
      a = read saved
      b = read saved
      pair = tuple(a,b)
      saved = let(g,pair)
    end
Site names are occurrences, not variables. Each read is written and paid separately; let binds its site name only in body. Children can be written before or after parent. Example B: countdown natural to 0; comparison returns an order case, choose selects exactly one branch (no eager evaluation).
    entry main
    const zero 0
    const one 1
    def main(x) root r
      a = read x
      b = literal zero
      c = compare(a,b)
      lo = literal zero
      eq = literal zero
      d = read x
      e = literal one
      n = sub(d,e)
      hi = call main(n)
      r = choose(c,order,0:lo,1:eq,2:hi,else:-)
    end
Each def has at least one parameter, a root, unique sites per definition; parameters aren't site names. ASCII identifiers. Definitions in any written order. Each child site used exactly once across whole occurrence tree including alternatives; no unused sites. Every def ends end. Calls exact arity, arguments left to right. No hidden constant: const one 1, don't duplicate numeric contents. Form syntax:
    s = read x
    s = literal one
    s = add(a,b)
    s = sub(a,b)
    s = compare(a,b)
    s = get(a,b)
    s = length(a)
    s = tuple(a,b)
    s = tuple()
    s = make(option,1,a)
    s = let(a,b)
    s = call helper(a,b)
    s = choose(a,order,0:lo,1:eq,2:hi,else:-)
    s = choose(a,option,0:no,1:yes,else:other)
Names a,b etc are previously or later written child sites. Read let binder via read s; branch payload read s.b0 for first written branch (not tag), s.b1 second. Exhaustive choice or else required. order.0 less, .1 equal, .2 greater. Get zero-based; wrong kind/outside yields none (option.0(empty)). Length wrong kind also none. sub saturates at zero. Only naturals, ordered tuples, cases. No loops, multiplication, division, modulo, Boolean operators; implement repetition through shrinking recursive state and base branch. Never use choose directly (including peeling let bodies) as arithmetic/get/length operand: let outside or call helper. Entry/local/literal/call W1 C0; arithmetic depends on widths; tuples/cases cost construction. Harness supplies finite W,C, not source. Avoid rebuilding. Let/choose structural. Before submitting: check call arity, literal declared, binder scope, empty and zero base cases terminate.
