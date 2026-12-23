# E3 notation in one page
One file per task, 01.loom…12.loom. Example complete program:
    entry main
    const one 1
    def main(x) root r
    a = read x
    b = literal one
    r = add(a,b)
    end
Constants unique natural contents; unary main. Helpers positive arity, exact call arity. Distinct parameter and site names per definition; all sites reachable, exactly one written parent each (including branches). Definitions and sites in any order. ASCII names. Each read fresh, each child evaluated left to right. 
    r = read x
    r = literal one
    r = add(a,b)
    r = sub(a,b)
    r = compare(a,b)
    r = length(a)
    r = get(a,b)
    r = tuple(a,b)
    r = tuple()
    r = make(option,1,a)
    r = let(a,b)
    r = call helper(a,b)
    r = choose(a,order,0:lo,1:eq,2:hi,else:-)
    r = choose(a,option,0:no,1:yes,else:other)
a,b etc are written sites, not variables. Let binds its own site r in body b only; reuse via distinct read r sites. Analysis executes only selected branch; payload binder read r.b0 for first written branch, r.b1 second (position, not tag). Exhaustive tags or else. Compare order.0 less,.1 equal,.2 greater. Valid get/length return direct value; get zero-based. Wrong kind/outside returns none (option.0(empty)); sub saturated. No loops/multiply/divide/modulo/Booleans; recursive calls. Direct or let-body-peeled choose prohibited in primitive/get/length operands; use outer let or helper call. Entry/read/literal/call W1 C0, let/choose structural. W/C finite, harness supplies grants. Each formation pays. 
