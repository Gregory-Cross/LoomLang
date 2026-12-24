# A shorter way to write a start (proposed, not a new edition)

The evaluator reads the resolved JSON taught by WRITE.md. This notation merely builds that JSON; no new execution or cheaper charge.

Example:
    start mine example
    profile a4-pair
    grant 200 30
    input five
    select main.sum 1
    pool five 5
    pool two 2
    entry main
    def main(x) = sum
    sum = add left right
    left = local main.x
    right = literal two
    end

Names consist of letters, digits, underscores or hyphens, beginning with a letter or underscore. Comments start # on their own line. Optional declarations [[...]] and builtin ["label"] lines, absent means empty. Context labels fixed by tool, schedule no-external-interruption. Entry unary. Each site is used once except two positions of one primitive may share one site; to read twice write two sites.

Site forms (one per line):
    a = local main.x
    b = literal one
    s = add a b              (sub compare mul divmod shl shr and or xor too)
    t = tuple a b
    k = case truth.1 a
    l = let a b
    g = get t i
    n = length t
    c = call f a b
    r = match s order 0:less 1:equal 2:greater else other
    r = guard test order.1 then yes else no
Guard unfolds exactly to ["case_of","test","order",[[1,"yes"]],"no"]. Outside named choice yields bare none, not else. Also r = if a == b then yes else no (operators < == >): compare at fresh r_guard site then guard at r. Use full binder names (let site name in its body, guard branch name r.b0). Do not put analysis directly in primitive/get/length operand. Match else none means no else. Ruled definition starts def f(x,y) rules, then one rule [["var","a"],["var","b"]] => body per written rule and body sites, end.

Finite right-fold definitions (not new core loops):
    fold-range sum(n) add zero one zero
    fold-tuple walk(t,i) add zero one zero
Labels zero, one, seed: first must hold 0, second 1. Range at natural n tests compare(n,zero), returns seed on equal, else combines n with recursive result at n-1. Thus folds n,...,1 from the right. Tuple starts at caller's natural i (normally zero), compare(i,length(t)), equal seed, else combines get(t,i) with recursion at i+1. Claim only tuple and 0≤i≤length(t). Operator is binary primitive, choose appropriate seed. Left-to-right operand evaluation, all per-turn prices retained. Call with separate read sites; macro names the exact function. Generated site IDs range: look test a b done step head tail dec n2 one; tuple: look test idx size t1 done step field t2 i2 tail t3 inc i3 one. Clash? smallest unused suffix _1,_2,...; no anonymous function. Line map shows all generated sites.

Run python3 short.py example.short example.json --map map.json, then ordinary evaluator. Tool prints loop's price structure, not new fee. Without start/profile/grant/input/select output shelf template (program, declarations, builtin_pool, pool). Source errors name line; expanded document retains evaluator's admission judgments.

## Exact old grammar and observations
Read [WRITE.md](WRITE.md) and [MODEL.md](MODEL.md), especially the old expression table. [short-example-old.json](short-example-old.json) is the exact complete old document of the opening example (the tool's fixed A0/M0/B0/P0 context and a4-pair). Start takes BATCH NAME. Grant W then C (work, construction). Select DEFINITION.SITE VISIT: only a priced site, e.g. compare, prim, read, call, entry of the entry definition, not a let or guard. Ordinary ignores eligible selection grounds; linked-exact may report structural-selection. All source directives may be placed at top level before/after definitions, fold names can be entry if the generated definition has one parameter. Relative entry vs first def placement determines program member order, preserving exact ordered template bytes. Source names on this subset are ASCII; full E4 JSON supports more.

Comparison values are order.0 less, order.1 equal, order.2 greater. If a case is of that choice but a different ordinal, it takes else; if natural or other choice, it gives bare none and skips else. A matched branch can read its payload with local d.r.b0 for first written arm at site r; a let named saved binds as local d.saved only in its body. Generated fold root is look (or suffixed when clashing); see emitted map for every role. No changes to core form, pricing or admission; unexpressible short text may still have a valid source in ordinary JSON.
