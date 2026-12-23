# An explicit occurrence notation (experiment only)
One line per written site, not one per dynamic event. Comments start # outside quoted names. Names use the shared reversible UTF-8 atom rule in NAME-RULE.md: ordinary safe ASCII words (never a keyword) stand literally; every other scalar name is % followed by lower-case hex of its UTF-8 bytes (empty = %); old JSON quoted names remain readable, not emitted. LF or CRLF ends a line; an invisible character even in a comment is refused. Every site has a name. Every child named in an expression is evaluated at that occurrence, in written order; repeated primitive positions pay again. No implicit dereference.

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
Other expressions (independent snippets, not one complete program), each own line and site:
    t = tuple(left:a,right:b)   # labels are notes, slots ordered; pays tuple
    j = literal one            # explicit index producer
    g = get(t,j)               # paid selector; zero-based
    n = length(t)              # paid natural length
    k = make(option,1,t)       # paid case
    l = let(g,body)            # structural; body may read l, only body sees it
    r = choose(k,option,0:no,1:yes,else:-) # structural analysis, b0/b1 bind payload
    c = compare(a,b)           # paid order tag; use choose(c,order,0:lo,1:eq,2:hi,else:-)
    decision = comparebranch(cmpSite,a,b,lo,eq,hi) # explicitly two named sites: c paid compare; b structural order branch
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
Translate: python -B notation.py translate example.loom program.json map.json. Inverse: python -B notation.py inverse program.json output.loom. The text holds the program member only: pool, declarations, admissions, grant and the rest of a start document are named on stderr and are not in the text. So the price of add(a,b) over a literal cannot be read off an inverse text; the value stands in the document's pool. With --graph-only write every binder in full (read main.x). Ordered graph output and its SHA bind the emitted UTF-8 bytes including original definition/site order. The separate canonical_content_sha256 ignores object member order only, not arrays/values/IDs. Graph equality is not byte identity of the original JSON document. Raw unqualified read x in graph-only is refused; literal %78 denotes the exact unresolved string in diagnostic graph-only transport, not an admitted binder. Output map relates each definition/site to line/word; explicit imported source provenance; not proof of original source meaning. This is a small notation for exact E3 graph data, not a new language, price table or compiler. 

Exact E3 price crib (SOURCE EDITION §b lines23–51): widths a,b, m=max(a,b), p=bits(2(a+b+2)), h(v)=natural width or1 for tuple/case; bits(0)=1. Work / construction:
|Site|Price|
|---|---|
|entry, local, literal, ordinary call|1 / 0 each|
|tuple j fields, sum s of h contributions|s+j+1 / j+1|
|make case payload v|h(v)+2 / 2|
|add x,y|a+b+3(m+1)+4p / bits(x+y)|
|sub x,y|a+b+a+4p+2(m+1) / bits(max(x-y,0))|
|compare|a+b+4+4p + (2m if equal widths) / 2|
|get tuple inside index i|2+bits(i) / 0|
|length tuple j|1+bits(j) / bits(j)|
|get outside/wrong kind; arithmetic wrong kind|h(left)+h(right)+1 / 0|
|length wrong kind|h(v)+1 / 0|
|let, choose/analysis, rule selection|structural; operands/body still pay|
No payment for merely writing a site. A paid construction costs even when a value name is reused. B14 prohibits live analysis directly (or let-peeled) inside primitive/get/length; an explicit ordinary helper call is legal and priced. A cut has requested pair and deficit, no additional paid debit. Use --record raw.jsonl for full actual record and --trace events.jsonl for each paid/refused event with source line/word, debit, cumulative and remaining pair, visit. Entry maps to definition opening; pre-entry ground without occurrence is start configuration, not a fabricated expression. Matching Linux regular evaluator, 1GiB/5s/64MiB child caps, not installed edition.

CLI exit0 of run means a complete evaluator response (including STOP or PRE_ENTRY), not proof of a claim. Inspect status. A checker false result maps the actual returned value site, not necessarily the earliest mathematical obligation that failed; trace can support further source reasoning. Graph-only inverse/translate is structural transport, not admission evidence; ordinary strict mode also checks the trial scope/tree/B14. This does not replace full reader or declaration admission. Imported compound constants need an external E3 start envelope; the convenience run only offers a natural input and explicitly declared natural pool values.
