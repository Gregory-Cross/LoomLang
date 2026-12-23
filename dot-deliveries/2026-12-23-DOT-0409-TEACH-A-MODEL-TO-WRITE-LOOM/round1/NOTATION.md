# E3 writing sheet — rule-first, explicit notation
Return one .loom text file per task, 01.loom ... 10.loom. Entry unary main. Input provided separately (not a constant). Natural numerals only; values are naturals, ordered tuples, and cases. A name is ASCII letters/digits/underscore (starts with letter); no dots except resolved binder references. Start:
    entry main
    const zero 0
    const one 1
    def main(x) root result
      a = read x
      b = literal one
      result = add(a,b)
    end
Each const name uniquely represents its natural (no duplicate numeric constants). Each def has positive arity and one root. Each written site has one name unique in its definition; a parameter cannot be a site name. Every child site is evaluated left-to-right, and MUST be used exactly once in its definition's occurrence tree including all alternative branches. No unused sites. A read is a fresh site each time. Site references are NOT variables or cached results. To use a result twice, use a let; only its body sees its binder (the let site name). Arrange definitions in any order. Call helper by name with exact arity.
Forms (site names a,b,c etc. refer to separately written sites, not variables):
    s = read x
    s = literal zero
    s = add(a,b)
    s = sub(a,b)
    s = compare(a,b)
    s = length(a)
    s = get(a,b)
    s = tuple(a,b)
    s = tuple()
    s = make(option,1,a)
    s = let(a,b)
    s = call helper(a,b)
    s = choose(a,order,0:lo,1:eq,2:hi,else:-)
    s = choose(a,option,0:no,1:yes,else:other)
For tuple fields syntax tuple(left:a,right:b) also works. Use read s for let binder in its body; read s.b0 for payload in first written branch, s.b1 second (branch position, not tag). Choose requires either exhaustive tags or else. order.0 less, .1 equal, .2 greater. compare yields order case, not natural 0/1. Builtin option.0(empty) is none. get is zero-based; length returns arity; wrong kind/out of range returns none. sub saturates at zero. No multiplication, division, modulo, loop form, Boolean operators or implicit destructuring. Implement repetition via ordinary recursive calls with base branch; natural counter or shrinking tuple. A direct or let-body-peeled choose inside an arithmetic/get/length operand is prohibited; bind the result outside operation, then read or call a helper. Do not evaluate both branches in advance. Branches must be separate written site trees even when results equal.
Entry, local, literal, ordinary call cost 1/0. Tuple j fields W=sum contributions+j+1 C=j+1; each natural contribution=bits, tuple/case=1. Case W=payload contribution+2 C=2. Get inside 2+bits(index)/0, length 1+bits(arity)/bits(arity). Add/sub/compare depend on widths; both balances finite. Avoid infinite recursion and unnecessary rebuilding. No price for let or choose itself. A result or refusal is not proof beyond the supplied input.
