# Independent common-method reader
Only COMMON-PAGE.md and its checksum read; verified SHA-256 44a7049e1d9d2cae8f0608380e1992e5f506f5e7833182cb207abd072f663a41. No implementation, author proof or result consulted; no execution.

## A small ordinary program with a callback obligation
Use mathematical pseudocode (not supplied resolved JSON):
 
    main(x) =
      let y = x + 3
      twice(y)
    twice(z) = z + z

Take admitted natural input x=2. The written main body first reads x=2 and a literal 3, forms 5 by natural addition, and extends its scope with y=5. The next written read obtains y=5; the call selects definition twice with this one argument. The plain callee body binds z=5; each of its two written argument positions reads 5 (count both despite equal content), and its natural addition gives 10. Forecast final value 10 for a sufficiently funded ordinary unmarked logical run.

Let all assigned amounts be nonnegative (W,C) pairs. Use R as a coordinatewise envelope for each of the five reached local/literal reads (three in main, two in twice); A23 for the addition on 2,3; A55 for the addition on 5,5; Q for the reached unary call's own quote; E for the top-entry quote. Each envelope must be at least the actual governing model quote, not merely an arbitrary annotation on source syntax. Pair addition is componentwise.

| Reached part | Proposed bound | Obligation |
|---|---|---|
| main initializer, x read and literal 3 | 2R | Each read quote fits R |
| main initializer, addition | A23 | The actual addition quote fits; result 5 |
| let | zero extra | Correctly binds obtained initializer result |
| actual argument y | R | Actual read quote fits; argument 5 |
| call twice | Q | Actual unary call quote fits; numeric target resolved correctly |
| callback for twice([5]) | 2R+A55 | Prove actual selected plain body's lawful returning computation with value 10 and exact cost at most the proposed callback amount; both reads and the actual addition quote are checked |

Thus the callback oracle can propose (10,2R+A55) for the reached argument vector [5], but its proposal is not evidence by itself. The exact operational body result and measured/model price need the subproof. Given this proven obligation, main-body bound is 5R+A23+Q+A55, and a covering grant for top-level logical return is:

    (W,C) >= E + 5R + A23 + Q + A55                (componentwise)

The top entry is added just once; no separate entry is added for twice, whose call quote and body amount are already accounted for. Structural let and forwarding have no extra charge according to the page. If the expression were instead a rule-selected body, the callback must demonstrate the actual first matching rule and its bound; a plausible alternative matching rule would not suffice. Recursion would need a separate decreasing-measure induction to discharge successive callbacks. Syntax fuel is fuel for this finite checker traversal, not an automatic runtime/resource bound.

## Trust conditions and missing numbers
To turn this symbolic expression into a numerical pair I need the published tariff for entry, local/literal reads, unary call, and the actual natural-add prices at 2+3 and 5+5, plus resolved expression/argument bindings. The page supplies neither numerical rate formulas nor the exact resolved input and admission schema. Therefore I do not infer a numeric allowance even for this small example. A more precise bound can use the five individual read prices rather than their common envelope; exactness of actual p does not imply p=b for a loose bound.

What this proves if all obligations hold and the common theorem is valid: a returning operational computation exists with that result and exact pair p≤b; the stated semantic Returns bridge gives an uninterrupted logical return with adequate covering grant. This is conditional on model/source correspondence, actual quote dom/case classifications, termination and selected-body obligations, and successful checker traversal. Missing callback, too little syntax fuel or unsupported output yields no bound, not a mathematical no. No machine memory, time, admission, compilation or interrupted-run claim follows.

PASS for comprehensibility of the interface and its symbolic accounting boundary. The actual common theorem, evaluator, source-to-graph bridge, exact prices and numerical grant remain independently unverified/NOT RUN.
