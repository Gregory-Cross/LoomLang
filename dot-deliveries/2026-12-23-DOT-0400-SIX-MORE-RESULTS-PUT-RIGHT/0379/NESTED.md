# Nested expression experiment (one page)
Each expression has an operation visibly marked **!** (a priced site) or **~** (a structural site that itself pays nothing). Entry is priced 1/0. A nested expression describes the operand dependencies, not eager simultaneous evaluation. Children return left to right, then the enclosing priced operation is reached; only the selected continuation runs. The separate start supplies pool values, allowances and observer.

    entry main
    def main(x) root
      @sum!add(@a!read(main.x), @b!lit(one))
    end

An @prefix is the written occurrence ID, not a variable. read uses the *resolved* name (main.x is parameter x); lit selects pool name one. No implicit reads or pooled arithmetic literals. If @id is omitted, writer allocates u0,u1,... in nested text encounter order, skipping all explicitly used IDs in that definition; a rule/let/branch binder can name the resulting ID by this rule. Inverse always writes every ID, so no renaming. &id denotes an existing written site (not a cached value); in E3 only both positions of the same prim may share a child; each reached position still evaluates and pays the whole expression below it, not only that site; n nested shared additions show n+1 marks and pay for 2^(n+1) events. Graph transport can preserve other malformed references without admitting them.

    @n!length(@t!read(main.p))
    @p!tuple(@a!lit(one), @b!read(main.x))
    @g!get(@t!read(main.p), @i!lit(one))
    @k!make(option,1,@a!read(main.x))
    @l~let(INIT,BODY)          # BODY can read main.l; INIT cannot
    @b~choose(order,COMPARE,0:LESS,1:EQUAL,2:GREATER,else:-)
    @r!call(f,A,B)           # ordinary call paid after arguments; self-tail replacement uses same call syntax

Add/sub/compare/get take two child expressions, length one, tuple any ordered count, call positive count, make choice/ordinal/payload; choose choice/subject/ordered alternatives/else (- means absent). The chosen payload name is main.b.b0 for first written branch, b1 second. Wrong-choice subject yields none, not else. Rule bodies:
    def f(p) rules
      rule con(option,1,var(v)) -> @found!read(f.r0.v)
      rule var(w) -> @fallback!read(f.r1.w)
    end
Rules tried in written order; match/selection/let structural. Every paid read/literal/add/sub/compare/get/length/tuple/make/call still has its operation marker. Exact prices in PRICE-CRIB; a marker means charged upon successful Commit, not necessarily paid if refused. The author may write unusual IDs/names as % then their UTF8 bytes in hex; inverse makes this escape deterministically. The transport-only orphan expression preserves otherwise unreachable written sites in malformed graph data; E3 admission rejects them. The translator preserves canonical UTF8 sorted-key graph bytes and ordered arrays, not original JSON whitespace. This is a notation experiment, not a new compiler or owner decision.

Corrected R1 name rule: read NAME-RULE.md. The writer emits a safe non-keyword ASCII atom or % plus lower-case hex UTF-8, empty %; no normalization. COMPACT and NESTED now emit an order row after each definition header with every site ID in original written order. The reader checks that this row is a bijection and restores that order; old hand-written texts without it still parse in traversal order. Schema-shape errors refuse with a JSON path or text locus before output instead of dropping fields; graph-only semantic admission remains separate. No claim of handling arbitrary size outside its explicit capacity/time/memory bounds.
