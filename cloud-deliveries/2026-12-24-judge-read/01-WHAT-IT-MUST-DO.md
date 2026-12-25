# What a judge must do so that "accepted" means "proved"

Written before the judge, its pages or its patch were opened (only the file names on that branch were seen).
Everything here is INFERENCE from knowledge of Lean 4's kernel; each claim marked (T) is to be tried.

*Text*: the file that the first program writes. *Kernel*: the function `addDecl` of the Lean binary that the judge runs in.
*Statement of c*: its type together with everything that the type needs, down to nothing.

"Accepted" must mean: there is a sequence of declarations, each let in by the kernel with checking on, that begins with the
empty environment, uses no axiom beyond a fixed list **with fixed statements**, and holds each listed name with the listed statement.

## A. Reading

1. Every byte is read by a total rule: unknown tag, wrong field count, left-over fields, a number that isn't one, a reference to a
   line not yet read, an index given twice, a text cut short: refuse. No default value (`getD`, `!`, `panic`) may stand in for a bad one.
   In compiled Lean a `panic!` prints and **goes on with a default value**, so a panic must be a refusal too.
2. Names keep their parts: `a.b` (two parts), `«a.b»` (one), `a.1` (number) and `a.«1»` (string) are four names.
3. Terms are built by the ordinary constructors, so that the cached fields (hash, "has loose variables", "has parameters") are computed here
   and never read. Compiled files carry those fields ready-made, and the kernel believes them.
4. A bound variable must be under enough binders, or at least below 2^20: beyond this the constructor panics and the cached
   "loose range" is a default one, so that an open term looks closed (T). The like for a level of depth 2^24.
5. No free variables, no metavariables (terms and levels).

## B. The kernel's own work: what the judge must hand over and not do itself

6. Definitions, theorems, opaques: `addDecl` with checking **on** (`doCheck`, `debug.skipKernelTC`), never `add`/`addAux`/
   `addDeclWithoutChecking`. Its error is a refusal; no `try` that goes on; no asynchronous route whose error is only a message.
7. Theorem: kernel infers the value's type, compares it, and wants the type in `Prop`.
8. Inductive types: hand over names, level names, number of parameters, types, constructors in order, whole mutual block at once.
   The kernel checks universes, positivity, parameters and *makes* the recursors, their rules, `k`, field counts.
   Text for these is at most compared, never entered.
9. Quotient: `quotDecl` once, after `Eq`, from the kernel's text. **The kernel may not check that `Quot`, `Quot.mk`, `Quot.lift`,
   `Quot.ind` are still free** (T): the judge must, otherwise a constant changes its meaning after use.
10. Axioms: refuse, but for the three (`propext`, `Classical.choice`, `Quot.sound`), and those **by statement, not by name**.
11. Unsafe and partial things: the kernel checks them under weaker rules (self-reference, no positivity). Refuse them, or show that
    nothing safe can name one. Simplest: only safe ones are ever handed over.
12. No name twice; also not a recursor's or an auxiliary name (`T.rec`, `T.rec_1`, `_nested…`) (T).

## C. What the kernel believes **by name** — the heart of "beginning with nothing"

With an empty beginning, the text itself supplies the constants to which the kernel gives built-in behaviour.

13. `Nat`: a literal `5` has type `Nat` whatever `Nat` is. If the text says that `Nat` is an empty inductive type, `5` proves `False`.
14. `Nat.add sub mul div mod gcd beq ble land lor xor shiftLeft shiftRight pow log2 succ`: on literals the kernel computes
    with GMP and never looks at the definition. A text with `Nat.add := fun a _ => a` gives `2 + 2 = 4` and `2 + 2 = 2`.
15. `String` (a literal has this type), and `String.ofList` or `String.mk`, `List`, `Char`, `Char.ofNat`, to which literals unfold.
16. `Bool`, `Bool.true`, `Bool.false`: answers of `beq`, `ble`.
17. `Lean.reduceBool`, `Lean.reduceNat`: the kernel **runs compiled code**. Harmless while they are opaque and the axiom
    `ofReduceBool` is refused; if the text makes `reduceBool` a *definition* `fun b => b`, no axiom is needed (T).
18. `Eq` for the quotient (kernel checks its shape), `Quot.*`; `eagerReduce` (only steers the order).

So the judge must compare 13–18, **with all they rest on**, with a source other than the text: fixed digests, or the
judge's own Lean library. Comparing at the end is enough, since an environment only grows; comparing before use is as good.
If one is absent, nothing is lost, but the judge must notice one that is present under any kind (a definition where an inductive type belongs).

## D. Order

19. The text's order is free: a declaration that names a later one is refused by the kernel. No order leads to a false theorem, once 9 and 12 hold.
    A judge that sorts by itself must refuse circles.

## E. The end

20. The wanted names are looked up in the **new** environment, not in the text and not in the compiled files.
21. A theorem is wanted as a *theorem* (or the kind is told), with its statement compared down to nothing: type, level names,
    and for each constant under it: definition (type and value), opaque (type and value), inductive type (all of the block, parameters,
    constructors in order), axiom (type). For a theorem used inside a definition the type is enough (any two proofs are equal).
22. The encoding that is hashed must be one-to-one (lengths or indices, tags for each kind) and the hash a cryptographic one;
    Lean's own `Expr.hash` has 32 bits and is no fingerprint.
23. The axioms are counted over the new environment, through types **and** values, theorems included.
24. The list of wanted names is fixed outside the text; an absent name, an empty list, zero declarations: refuse.
25. The caller must see refusal: exit code, crash (stack, memory, time), no old output file left standing, no "accepted" line
    that the text itself could print (a name or string with a line break).

## F. Around it

26. The judge runs with the pinned Lean alone: its search path holds none of the judged files, it isn't built by the judged package,
    and it imports none of it (an import can run initializers, and brings notations that change what the judge's source says).
27. Building a Lean project runs its code. Against a mistake that is no matter; against malice, build and judge must be on two machines,
    since a build can overwrite the judge. The page must say which of the two is claimed.

## What the text may say wrongly without harm

| said wrongly | outcome | why |
|---|---|---|
| a proof | refusal | the kernel infers its type |
| recursors, rules, `k`, field counts, "is recursive" | nothing, or refusal if compared | the kernel makes its own |
| unfolding hints (heights, `abbrev`, `opaque`) | nothing or a very slow run | they choose which side unfolds first; both choices are sound |
| binder names, implicit or explicit, `mdata` | nothing | the kernel passes over them; readers of a printed statement may be misled |
| order | refusal | the name isn't there yet |
| `safe` for something unsafe | refusal | then it is checked as safe |
| opaque for definition, definition for theorem | refusal, or a weaker thing that is still true; the fingerprint must show the kind | opaque hides an equation, no more |
| left out | refusal | needed name absent, or a wanted one missing |

## What it may **not** say wrongly without a comparison

The statement itself; every definition, inductive type and axiom under it; the constants of part C. These the kernel can't judge:
to the kernel a wrong `Nat.add` is as good a definition as any.
