# An explicit occurrence notation (experiment only)
One line per written site, not one line per dynamic event. Comments start # outside quotes. Identifier words use letters, digits, underscore, hyphen; quote unusual names as JSON strings. Every site has a name. Every child named in an expression is evaluated at that occurrence, in written order; two positions of one primitive may name the same site and each evaluation pays again. No implicit dereference.

A complete first program (unary natural input, adding 1):
    entry main
    const one 1
    def main(x) root sum
      a = read x
      b = literal one
      sum = add(a,b)
    end
A read costs (1,0); literal selection (1,0); entry (1,0). Add, sub, compare cost the exact E3 width prices; nothing is charged by writing a constant declaration. The initial pool/allowance is outside program. At input2, add widths2,1, p=bits(10)=4, work3+3×3+16=28, construction2. Total W31,C2; result3. Run with matching pinned Linux evaluator:
    python -B notation.py run example.loom --input 2 --work 100 --construction 100 --evaluator /path/to/evaluator --lock /path/to/shared.lock
Other expressions, each own line and site:
    t = tuple(left:a,right:b)   # labels are notes, slots ordered; pays tuple
    j = literal one            # explicit index producer
    g = get(t,j)               # paid selector; zero-based
    n = length(t)              # paid natural length
    k = make(option,1,t)       # paid case
    l = let(g,body)            # structural; body may read l, only body sees it
    r = choose(k,option,0:no,1:yes,else:-) # structural analysis, b0/b1 bind payload
    c = compare(a,b)           # paid order tag; use choose(c,order,0:lo,1:eq,2:hi,else:-)
    b = comparebranch(c,a,b,lo,eq,hi) # explicitly two named sites: c paid compare; b structural order branch
    answer = call helper(a,b)  # paid exactly once after args; no extra body entry
    next = again(a)           # explicit paid self-call, only tail position; no separate loop tariff
Write each root/branch body as its own finite occurrence tree; references are site names, not cached values. If a value must be reused, bind it using let and write each paid read separately. Tuple field labels are spelling only: no new named-record runtime and no hidden index literal. The input pool contains numeric constants; negative integers need a declared signed carrier, not an E3 literal. A branch binder can be read with read r.b0 or fully resolved read main.r.b0; a let binder read l; parameter read x. Rule bodies see pattern variables but not the definition parameters:
    def peel(x) rules
      rule con(option,1,var(v)) -> body
      rule var(w) -> base
      body = read v
      base = read w
    end
The constructor head may have no payload pattern (con(option,0)); choice uses builtin option/order/truth or explicit choice name count declaration (e.g. choice verdict 2). No priced match-head row; calling pays before selected body. Rules ordered; no rule match may stop with failure.
Use import numbers SHA name1,name2 to copy exactly named definitions from the explicitly supplied bound library file (--library FILE). SHA is full file SHA256, no auto dependency closure or runtime module operation; enumerate all required helper definitions, resolve collisions/refuse missing dependencies. Imported literal data must be supplied by matching pool in a start; import itself creates no paid operations. 
Translate: python -B notation.py translate example.loom program.json map.json. Inverse: python -B notation.py inverse program.json output.loom. Canonical graph bytes preserve exact ordered children/branches/rules and IDs, not JSON whitespace or field order. Output map relates each definition/site to line/word; explicit imported source provenance; not proof of original source meaning. This is a small notation for exact E3 graph data, not a new language, price table or compiler. 
