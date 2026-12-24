# Independent cookbook reader, first matching element
Read only PAGE-DRAFT.md and its READER-PAGE.sha256 binding; verified SHA-256 a8cefee4aab7b3f82e0309bc7f9233a7682ee45de8ce085674aaec4dd7a9d3ec. Neither tool/translator source, other files nor author outcomes were inspected. No execution.

My first attempt uses the cookbook's proposed text syntax exactly as in first-hit.loom and first-none.loom. The two source files share this program:

    main(t) = first(t, 0)
    first(t, i) =
      if i = length(t) then option.0
      else if t[i] < 6 then first(t, i + 1) else option.1(t[i])

The input and grant lines are respectively input <2, 5, 8, 10> or input <2, 5>; both use grant 100000 10000 as prescribed. This combines pattern 4 (choose), 5 (call), 6 (tuple index), 7 (length), 9 (optional answer), and 10 (last-place recursion). I use the if in a branch, not inside arithmetic or tuple access.

| Input | Hand trace | Forecast |
|---|---|---|
| <2,5,8,10> | i=0 (2<6), i=1 (5<6), i=2 (8 not <6); no later scan | option.1(8) |
| <2,5> | i=0 (2<6), i=1 (5<6), i=2 equals length; none | option.0 (canonical printed none may be option.0(⟨⟩), not specified in draft) |

The index begins at 0, and each rejected element increments by 1; the length guard is reached before any access at the end. This terminates on the specified finite natural tuples given sufficient work/construction and no interruption. If a candidate value equals 6 the inner "<" test is false and it returns that value, so the predicate includes equality.

The draft explicitly demonstrates if-then-else, optional result constructor option.1(x) and an indexed self-call with a length guard. It labels option.0 as none but does not explicitly give the source spelling of the empty payload, and nested else-if is not shown. A condition using t[i] rather than a local/literal is also not illustrated. I predict these are intended expressions under the listed patterns, but cannot independently guarantee parser acceptance. Hence the files are frozen original attempts in the proposed written form, not tested runnable source. If the grammar does not support one of these combinations, the semantic program is pseudocode until that syntax is clarified; no post-hoc correction has been made. The numeric grant is the page default, not a hand-derived tariff or guarantee.

PASS for conceptual completeness of the cookbook patterns, with concrete reader uncertainties about compositional grammar and empty option spelling. No actual result or price claim.
