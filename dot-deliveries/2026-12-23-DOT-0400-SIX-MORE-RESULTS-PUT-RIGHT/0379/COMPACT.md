# Compact postfix experiment (one page)
One token per written site: **!** priced site (entry has its own 1/0 charge), **~** structural site. Each token is marker, optional site ID, colon, operation and positional metadata. Read dependency order from left to right; keep a temporary stack of *site references*, not evaluated values. A token consumes its ordered child references and pushes the newly named occurrence. This stack is only a way to describe the graph: at runtime only reached expressions pay, and only the chosen continuation executes.

    entry main
    def main(x) root
      !a:r:main.x !b:v:one !sum:+
    end
a=read(main.x), b=literal(one), sum=add(a,b). Last stack item is root. No implied read, literal or cache. For unnamed tokens !:r:main.x or ~:b, assign u0,u1,... in token encounter order skipping all explicit IDs in the same definition. Inverse always includes names. &id pushes an existing site; does not create a new site or reuse a previously obtained value. Only both positions of one prim may share under E3, and each position evaluates and pays the whole expression below it: n nested shared additions show n+1 marks and pay for 2^(n+1) events.

|token op|ordered children consumed; metadata|
|---|---|
|!id:r:name, !id:v:pool|0; resolved local or pool name|
|!id:+, !id:-, !id:?|2; add, sub, compare|
|!id:g, !id:n|2 get, 1 length|
|!id:t:j|j ordered tuple fields|
|!id:c:choice:j|1 payload; case choice and ordinal|
|!id:f:def:k|k ordered call arguments; paid ordinary call, even self-tail|
|~id:b|2; let initializer, body; full binder d.id|
|~id:s:choice:ordinals:e|subject then alternatives in ordinal-list order then else if e=1; e=0 no else, - empty list|
Choosing from order: 0,1,2 are less/equal/greater; e=0 means no else. Wrong-choice subject returns none. A chosen payload is d.id.b0 for first written branch. All branch reference producers are written before structural choose but only the chosen branch evaluates. A rule is 'rule con(option,1,var(v)) -> !found:r:f.r0.v' in def f(p) rules; first match wins, matching structural, paid call before body. Rule order and field order unchanged. 
Names containing other characters use % and hex UTF8 bytes; inverse deterministic. An orphan expression is graph transport-only for any unreachable sites; E3 admission rejects these. External start has pool, allowance and choice declarations. PRICE-CRIB gives exact rules; ! marks operation eligible for charging, a refused operation pays zero. This is not assembly, a runtime stack machine, or an adopted syntax.

Corrected R1 name rule: read NAME-RULE.md. The writer emits a safe non-keyword ASCII atom or % plus lower-case hex UTF-8, empty %; no normalization. COMPACT and NESTED now emit an order row after each definition header with every site ID in original written order. The reader checks that this row is a bijection and restores that order; old hand-written texts without it still parse in traversal order. Schema-shape errors refuse with a JSON path or text locus before output instead of dropping fields; graph-only semantic admission remains separate. No claim of handling arbitrary size outside its explicit capacity/time/memory bounds.
