# What EXACT.md and 03-GRAMMAR.md still leave unsaid, or say in two ways

E = EXACT, Gr = 03-GRAMMAR. **question** -> what this reader does; why. **[doc]** another answer gives another document, **[read]** reads or refuses other texts, **[line]** names another line, **[!]** the pages contradict each other.

## Lines and columns

1. **[read]** What may begin a line at all? E 3 lists items, next parts, inner parts, arms, `else`, `+ - *` (allowed) and `(`, `[` (never). Nothing on `then`, `=`, `->`, `is`, a comparison, or the operand after `x +`. -> Anywhere but in column 1. So `x +` and then `1` further left is read, while `x` and then `+ 1` there isn't.
2. **[read]** "Inside brackets lines may begin anywhere but in column 1": is that for all, or only for `+ - *` and operands? `f(if a = 0 then 1` / `  else 2)`. -> `else`, next parts, arms and inner parts keep their column rules inside brackets; the sentence frees only the rest. `(` and `[` never begin a line there either. Gr repeats the rule for `else` with no word on brackets.
3. **[line] [!]** `let a = 1` and below it a line in a wrong column: "a missing line below names the line of the let", but also "the line is that of the sign found there". -> If nothing follows, or `)`, `]`, `>`, `,`, or a line in a column where something outside goes on: the line of the `let` or `if`. Otherwise (another column, another sign): the sign found. The same for `else`.
4. **[read] [!]** An `else` in the middle of a line that isn't the line of its `if`: `if x = 0 then f(1,` / `  2) else 3`. E: "stands in the line"; Gr: "in the line of its `if`". -> Refused, as Gr says. It is a natural text, so I doubt that it is meant.
5. **[read]** "If this `if` came right after an `else`": also with a name between, `else q:if`, or a line break? -> Yes for both. E says "also with a `name:`" only for `then`.
6. **[read]** "No `;` may end anything in it outside brackets": does it hold for a part that begins its own line but lies inside one that doesn't? `let a = if q then` / `    let b = 1; b`. -> Yes, it holds until brackets.
7. **[read]** `;` below the last arm of a case: a further arm or the next part of an outer let? -> An arm if a case or `else ->` follows, otherwise the outer one. An outer answer such as `truth.1` is then taken for an arm and refused at what follows.
8. **[line]** Is the part behind `=` of a definition an "inner part"? E lists `let x =`, `then`, `else`, `->`. -> No; so `main(x) = let a = 1; a` is read, and the first line below `=` may stand anywhere but in column 1.
9. Column in characters or in UTF-16 units? -> Characters. It matters behind a quoted name with rare signs.
10. The column of further arms when the first follows `;` -> that of the first arm.

## Names and values

11. **[read]** A label written out that is also a constant's name with another value, `'7' = 8` beside a `7` -> refused where the value is met. E: "no clash is mended" speaks of sites only.
12. **[!]** "A let may have the name of a parameter … if written with quotes" and "if a name is taken by a parameter, the text is refused". -> For a definition with a root the second wins, so quotes help only for the variables of rules, contents and constants. The word "parameter" in the first sentence helps nowhere, unless `p1` is meant.
13. **[read]** After `let 'v' = …` over a variable `v`: what is `v`? -> The let; the variable stays `'r0.v'`.
14. **[doc]** Is `'s.b0'` a name also when the arm has no name for its content? -> Yes, "the written name in full".
15. **[read]** Contents and "stands on the left of the definition" -> for rules the variables of this line. The parameters from `rules f(p)` don't count.
16. **[read]** "The same expression" for two operands with one given name -> the same signs apart from brackets, blanks and lines; `x` and `'x'` count as different.
17. **[doc]** `const x`, "a label of the pool made so far": so far in which order? -> That of the sites, so with `!=` a label from the else-part can be used in the then-part. The refusal hangs on this too.
18. **[read]** Name of a constant that is also one of a definition (`f = 1`, `f(x) = x`) -> allowed, nothing forbids it. D: "one name for two things is refused".
19. **[read]** Names of definitions, parameters, variables: which rules? -> Definitions and parameters not empty, no dot, parameters not `entry` (the document's rule), looked at in step 4. Variables are free. E says it only of sites.
20. **[read]** `"` in a quoted name -> read, since E forbids only the backslash. The document then needs `\"`, which the evaluator refuses.

## What is refused at all?

21. **[read]** The number of a case too large (`truth.2`). E 7 has only "declared choices". -> Refused, as a case that isn't declared.
22. **[read]** A case without `else` that leaves a case out; the same arm twice; an `else` though all cases are there. No page says anything. -> Read, the evaluator judges (`incomplete-case-coverage`). The writer would be better served by a refusal with a line.
23. **[read]** Arms of two choices, or another one than after `of` -> refused as form, at the arm; the document can't say it.
24. **[read]** Arms after the `else` -> refused at the arm. Gr allows an `else` arm anywhere and more than one.
25. **[read]** Depth: no page gives a limit. -> 250 expressions inside each other, 250 constants that are first met inside each other. Refused as form, so before every fault of a name. A label of more than a million signs is refused too.
26. **[!] [read]** A definition without parameter: Gr allows `f() = 1`, DESIGN says that it can't be written. -> Refused as form at its line; `rules f()` too.
27. **[read]** `rules f(p)` with no line of f -> read, `"rules":[]`; its place is that of this line. The evaluator refuses it.
28. **[read]** `rules f(p)` below a line of f -> refused as form at the line `rules`.
29. **[read]** `select` with a site that isn't there, count 0 -> read. Nothing in E 7 speaks of it.
30. **[read]** `choice truth 2`, a choice declared twice, a constant twice, two orders for one thing -> refused as "a line that stands twice". Several lines `builtin` add up.
31. **[read]** `{word}` in `builtin` and `order`: not defined. -> A name, quoted if it isn't plain (`'body-look'`), and also reserved words without quotes. Is `builtin` allowed to name labels that aren't constants? E: "constants".
32. **[doc]** `order of definitions: parameters root sites`: for definitions by rules -> `root` and `rules` mean the same here. `order of document` needs exactly the members that are there, four or eleven.
33. `order of f:` without `()` -> the same; `definitions`, `program`, `document` without `()` are the three others, with `()` definitions of that name.

## Which fault, which line (E 7)

34. **[line]** Step 3 lists "two with one value, unknown ones, choices". A row of ranks? -> No: constant by constant from the top. Two with one value: the later line. An unknown name: the line of the word. A circle: the first constant of it.
35. **[line]** Step 4, "each expression before its parts": and the parts among each other? -> In the order of the sites, so with `!= >= <=` a fault in the else-part (also in all lines below such a guard) comes before one in the then-part. A reader from the top expects the other.
36. **[line]** Step 4, which first within one expression? -> The taken name, then as E lists it. For a `case` the choices of all arms, then the parts; the name of a content only when its arm is reached.
37. **[line]** An if as an operand: line of the operator or of the if? -> Of the `if`: it is the part that is wrong.
38. **[line]** The number of operands of an operation -> the line of its word, not of the `)`.
39. **[line]** Second name `a:(b:x)` -> form, line of the first name.
40. **[line]** The first sign of a part with a name: the name or what follows? -> For `if` and `case` the name, for others what follows. A bracket in front doesn't count.
41. **[line]** Rank of `order of` for a definition that isn't there -> last, with the other orders. Order of `input`: missing line first (line 1), then its own faults; unknown constants in it at step 5 as well.
42. **[line]** Too long names (400) -> in step 4, together with the taken names.
43. **[line]** Hidden signs by "Unicode C" include signs not yet assigned, so the answer hangs on the Unicode version of the machine (and on private-use signs, which are visible in some fonts).
44. `1.5` -> the point can't be read, so step 1. The same for `t.x` and `truth. 1`. `0b` alone and `7abc` are two signs beside each other, step 2.

## Sites and price of reading

45. **[doc]** A guard inside brackets as the last line, `(if q then 1; 2)` below another guard -> goes on counting with the lines above, by "R keeps the count" and spare brackets.
46. **[doc]** For a guard with `>=` the site of the then-part stands behind all that follows the guard. This follows from E 6, but a person who reads the document will search for it.
47. `lines` for a let or guard: line of its first sign. For `f(…)[0]` the line of `[`.
