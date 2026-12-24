# What the pages leave unsaid

Form: **question** -> what this reader does; why. *Said* marks the words that exist. W = WRITE-TEXT, D = DESIGN, N = NAMES, S = SHEET.
Marks: **[doc]** another answer gives another document; **[read]** another answer reads or refuses other texts; **[!]** can mislead a writer, or two pages pull apart.

## A. Names of sites (the pages promise "one text, one document", but no list of the parts of a way exists)

Known from the pages: `body-then-left` (D), `r-is-left` inside `let r = …` (N), "a let line and the next line after a guard add nothing" (N), "later guards are counted" (N), `_1` for a clash (N, about another tool). All else below is chosen.

1. **[doc]** Way of a definition's root -> `body`; taken from `main.body-then-left`. No sentence says so.
2. **[doc]** Site of a `let` line -> the name itself, `r`, since `local` must say `main.r`; its value is `r-is`. N shows only `r-is-left`.
3. **[doc]** What follows a `let` -> the way that the let itself would have had (`body`), not something below `r`. From "adds nothing to the way".
4. **[doc]** Name of a guard -> `body-guard1`, `body-guard2`, … Said is only that guards are counted: not the word, not where the count starts, not whether the first bears a number (N says "the 136 are **later** guards"), nor whether `body` stands before it.
5. **[doc]** What the count of guards covers -> one block; inside a `then` block it begins again (`body-then-guard1`). Unsaid.
6. **[doc]** Does a guard with a name of its own count? -> No, so that naming a new guard moves no other name. The aim of N ("whoever must keep them writes the name") needs this, but no page says it.
7. **[doc]** Parts of `if` -> `then`, `else`, and for the question `test` (a comparison: the site of `compare`) or `on` (the value before `is`). Only `then` is on a page.
8. **[doc]** Is the comparison a step of the way? -> Yes: `body-test-left`. A reader could as well say `body-left`.
9. **[doc]** `a + b`, `a - b`, `a*b`, `compare(a, b)`, `divmod(a, b)`, the other operations -> `left`, `right`. Only `left` is on a page, `right` follows.
10. **[doc]** Arguments of a call -> `arg0`, `arg1`; from 0, as Loom counts fields. The parameter's name would be another good answer (it survives a new argument in front).
11. **[doc]** Fields of a tuple -> `field0`, `field1`.
12. **[doc]** Content of a built case -> `content`.
13. **[doc]** `t[i]` -> `of` and `at`; `length(t)` -> `of`.
14. **[doc]** `case x` -> `on` for x; `case2` for the branch of number 2 (the number of the case, not of the line; so moving a branch renames nothing); `else`. A dot as in `leaf.2` can't stand in a name.
15. **[doc]** Bodies of rules -> `rule0`, `rule1`, counted from 0 like `r0` in `f.r0.v`.
16. **[doc]** A made name that is taken (by a parameter, a let, a written name, another made name) -> `body_1`, `body_2`. N says this of the old tool; whether of this one is open.
17. **[doc]** Do the parts of `body_1` say `body-left` or `body_1-left`? -> `body-left`, so one clash renames one site.
18. **[doc]** Does the clash look at the whole definition or only at what stands above? -> The whole. Otherwise a name written further down would make a site twice.
19. **[doc]** Where does a way start after `name:expression`? -> At that name, `small-then`. Said in N.
20. **[doc]** What follows a named guard -> goes on from the block's way, not from `small`. Follows from 3.
21. What of the limit of 400 signs? -> For made and written names, after `_1`; counted in Unicode characters; 400 passes. D says "a name of more than 400 signs" and not which.
22. "Sites" of definitions by rules have parameters without names -> see 45.

## B. `name:expression`

23. **[doc]** Which part does the name take? `a:x + y` -> the whole sum. At the start of an expression, a line, an argument, a field or a bracket it names everything that follows in there.
24. **[doc]** To name the left operand -> `(a:x) + y`. Follows.
25. **[doc]** Right of a sign, `x + b:y + z` -> just that operand, `b` = y; of `+` it takes a product, `x + b:y*z`, of `*` a field. Unsaid. (Two readers will differ here first.)
26. **[doc]** `if q:a = b then` -> q names the site of the comparison; `if q:x is option.1` names x, for there is no other site. Without this the comparison of an old document couldn't be named, which D promises.
27. **[read]** `small:if …` (N) is allowed for a guard, an if with else, a `case`. In front of `let` -> refused, the let has its name.
28. **[read]** Two names, `a:b:x` or `a:(b:x)` -> refused.
29. **[read]** In front of a branch, `leaf.0(v) -> a:v` names the value. `a:leaf.0(v) ->` is refused.
30. **[read]** In `input` and in constants -> refused, since a value has no site.
31. May a written name be that of a let, of a parameter, of another site? -> No (the document forbids it). Of a content, a constant, a definition? -> Yes, they live elsewhere. "One name for two things is refused" (D) could forbid it too.

## C. Members of the document

32. **[doc]** `batch`, `start` -> `"mine"` and the name of the entry (`main`). No page says anything. A reader gets no file name, so it can't be that.
33. **[doc]** `context` -> as in `first.json`; edition 4 gives `a4-pair`, else `a3b-pair`. That it is never `a3a-pair`, also when it would do, is a choice; how an old document with `a3a-pair` is written is unsaid (against "everything that an old document holds").
34. **[doc]** `selection` without a line -> `[entry, "entry", 1]`: it is there in every program and has a price, so it is right also with `linked-exact`. The shelf mostly selects the root site; the root may have no price (`let`, `case_of`).
35. **[doc]** Order of the top members -> `first.json` (W calls the result "the document", S gives no order; the starts under `loops/` have another order). Same for `parameters, root/rules, sites`, `patterns, body`, `W, C`.
36. **[doc]** `admissions` and `offered` -> `input`.
37. **[doc]** `builtin_pool` -> `[]`.
38. **[doc]** `declarations` -> a list of pairs in the order of the lines `choice`. E4 also takes an object.
39. **[doc]** Order of `definitions` -> of the text, not the entry first. `main` may stand anywhere.
40. **[doc]** Order of `sites` -> as the text is read: a site before its parts, and `then` before `else`. For `!= <= >=` the document names the `else` side first; a reader that walks the document gets another order.
41. **[doc]** A guard or let in this order -> the site, its question or value, its `then`, and only then the lines below.
42. The line of a site (`lines`) -> where its first sign stands; of a let or a guard, the line of `let` or `if`; `a + b` has the line of `a`, though the sign or a bracket may stand on another. D promises "each name with its line" and no more.
43. **[!]** JavaScript moves members such as `"7"` to the front of an object. `raw` keeps the right order; `Object.keys` and `JSON.stringify` don't. Any browser version has this trap if labels are digits.

## D. Comparisons, choices, rules

44. **[doc]** `= < >` -> `[[1|0|2, then]], else`; `!= >= <=` -> the opposite case with the branches swapped, `[[1|0|2, else]], then`. Not said, but the only way without writing a site twice.
45. **[doc]** Names of parameters of a definition by rules: the text has none -> `p0`, `p1` (S has `p` for one). If every line uses the same variable, that name would be natural as well.
46. **[doc]** When is a definition one by rules? -> Two lines or more, or a case on the left. So `f(x) = x` has a root, and `f(x) = 1`, `f(y) = 2` are two rules of which the second never fits. Refusing that would be kinder; nothing is said.
47. **[!]** `option.1` without content means two things: in `case` and `is` it fits any content, on the left of a rule only the content `⟨⟩` (S, "an empty list if that is ⟨⟩"). `last(option.1, x) = …` silently fits nothing with a real content. No page warns. Kept as S has it; it deserves a refusal or a sentence.
48. **[read]** Other patterns (`7`, `<a, b>`, `option.1(<>)`) -> refused: the document has only `var` and `con`. W says "a case on the left".
49. **[read]** The lines of one definition by rules with something between -> refused at the later line, as one name for two things. A remark or an empty line between them is fine.
50. **[read]** `is not option.1(v)` -> refused: v would have no place where it holds. (Below a guard it could hold; the document allows it.)
51. **[read]** A `case` without `else` -> must name all cases, refused at the line of `case`; then the document has `null`. A `case` with all cases and an `else` -> allowed, the `else` is never taken. The same case twice, or two choices in one `case` -> refused at the second.
52. **[read]** A `case` with only `else`, or no branch -> refused, nothing says which choice is meant. So a choice with 0 cases can be declared but not asked about; an old document could do it.
53. **[read]** Number of a case too large, unknown choice -> refused here, at the line of the case. The pages leave open whether the text or the evaluator does it ("The evaluator still judges the document").
54. **[read]** `choice` line below its use -> fine. A second `choice` of one name, or of a built-in one -> refused.
55. `if x = truth.1` -> read, though it always gives none. W says no message warns.
56. **[read]** `_` -> a name like any other, so `f(_, _)` is refused as one name twice. No sign for "I don't need this" is given; for a content one leaves the brackets out.

## E. Lines and columns

57. **[read]** May an expression go on in the next line? -> Yes, if it begins further right than the lines it belongs to; inside brackets anywhere but in column 1. W says only "what belongs together begins in the same column", and "everything else further right".
58. **[read]** Hidden characters: which? -> controls (tab too), format characters, all blanks but the plain one, half surrogates, U+2800 (the list of the playground). CR LF at a line's end is fine, CR alone isn't, a byte order mark is refused. They are named before every other fault, also when they stand further down. Look-alike letters (Cyrillic а) and two spellings of é pass: D's "what could mislead in earnest" doesn't mention them.
59. **[read]** `else` in its own line -> exactly in the column of its `if`; behind a name, `small:if`, either column. In a chain `else if` the next `else` may stand below the first `if` or below its own. This holds inside brackets too. The pages show one example.
60. **[read]** Which `if` has the `else` in one line, `if a then if b then 1 else 2`? -> The inner. The outer is then refused if nothing follows.
61. **[read]** `then` or `->` at the end of a line, and lines with let and guards below, further right -> allowed. Likewise behind `=` of a `let` and behind `else`. W shows this for a definition only.
62. **[read]** Depth: 250 expressions inside each other, else refused ("give a part of it a name with let"). The number is a choice; without names of its own no expression gets there, because of the 400 signs. Lines of let and guards have no limit.
63. **[read]** `case` inside an expression -> refused; it stands at the start of a line or right behind `=`, `then`, `else`, `->`. `let` likewise.
64. **[read]** A block on the line of its head, `f(x) = let a = 1` -> its other lines stand below that `let`.
65. **[read]** Semicolons -> refused as an unknown sign. No page mentions them.
66. **[read]** A line below the answer -> refused at that line; a `let` or guard as last line -> at its own line ("line 2: this if has no else …", D).
67. **[read]** Items may stand in any order and be mixed with definitions, but for `edition`: "at the top" -> before every other line but remarks.

## F. Lines around the program

68. **[read]** `input` or `grant` missing -> refused at the last line that isn't empty. A silent 0 would mislead, and `grant` is required by the evaluator. Still, "each text has exactly one document" and `price` would be content without them; unsaid.
69. **[read]** `main` missing -> the same. `main` with two parameters or by rules -> at its line.
70. **[read]** The same line twice (`input`, `grant`, `edition`, …) -> refused at the second.
71. **[read]** `edition 3` -> allowed, is what holds without a line. Other numbers refused.
72. **[doc]** `entry`, `start`, `select`: no page names them, yet D says all of the shelf comes back, and the shelf has an entry `check`, other `start` names and other selections. Chosen: `entry NAME`, `start BATCH NAME`, `select DEFINITION.SITE COUNT`. Pure invention.
73. **[doc]** `rules`: no page names it. Chosen: `rules f(a, b)` in the line above, which gives the parameters their names and makes also one plain line a rule. Something like it is needed, or such documents can't be written.
74. **[doc]** `order of f(): …` (D, only this) -> names with commas; made names plain, others quoted; what isn't listed follows in the usual order; an unknown or repeated name is refused at this line. "Order of members" could also mean pool, definitions or the top; nothing shows how those would be written. The empty `()` has no explanation.
75. **[read]** These words are names elsewhere: `main(input)` is in W itself. In column 1 `input (` and `input =` begin a definition or constant.
76. **[doc]** Binary numbers, `["natural", 3, "011"]`: no page says how. Chosen `0b110`, highest digit first. The label is still the number in decimal.
77. `const`: no page names it -> no meaning; `const x = 1` is refused.
78. A selected site without a price -> written as asked; the evaluator refuses it only with `linked-exact`.

## G. The pool

79. **[doc]** Labels: nothing is said. -> The value as one writes it: `7`, `truth.1`, `<>`, `<12, 18>`, `option.1(5)`, with constants by name; more than 60 signs -> `value`. A clash gives `_1`.
80. **[doc]** Order -> first use in the text, a value behind its parts; a constant at its own line.
81. **[doc]** A constant's label is its name, also for literals of the same value elsewhere: with `five = 5` each `5` is `five`.
82. **[doc]** A constant that nobody uses -> enters the pool. It is the only way to keep such entries of an old document.
83. **[read]** Two constants of one value -> refused at the second (the document can't hold both), so also `a = b`.
84. **[doc]** Two spellings of one number, `6` and `0b110` -> one entry; a constant's spelling wins, then the first in the text.
85. **[read]** What may stand in a constant -> numbers, tuples, cases, other constants, also from further down. No arithmetic, no call. Two that contain each other -> refused. So `leaf.1(0)` is only looked up in a constant and built in a program: brackets build only there.
86. **[read]** Constants in `input` -> allowed.
87. `<>` in an expression -> built (`["tuple", []]`), by "brackets build", although it has nothing in it; in W's price remark only "a number, truth.1 and a constant" are looked up.

## H. Signs and names

88. **[read]** Letters of a name -> any Unicode letter or `_`, then also digits. Capitals mean nothing. A `-` isn't allowed without quotes, although made names have it.
89. **[read]** `'any name'` -> may hold everything but hidden signs, `"` and `\` (the document can't hold those); a `'` is written twice; ends on its line. Definitions, parameters, sites: not empty, no dot (E4).
90. **[read]** Reserved are `let if then else case is not`; quotes free them. `compare length divmod shl shr and or xor` can't name a definition unless quoted; `'and'(a, b)` then is a call. `mul` is free: the text writes `*`, and the shelf has a definition `mul`.
91. **[read]** Who may share a name? Refused: two of parameter, let, content and constant that could both be meant; constant and definition. Allowed: a definition and a parameter (`sum` in the shelf), a choice and anything.
92. **[!]** "A name stands for one thing in a definition" -> yet W uses `old` in two lines of `last`. So the same content name in two separate branches is allowed too (`leaf.0(v) -> … leaf.1(v) -> …`). Two `let v` in separate branches are refused: both would be the site `v`. A content may not share the name of a let anywhere in the definition; in rules, variables of different lines are apart. Read strictly, W forbids the first.
93. **[read]** A name that is used nowhere, a definition that nobody calls -> fine.
94. **[read]** `entry` as parameter, let or site -> refused (E4); as content or definition fine.

## I. Operators

95. **[doc]** `*` before `+ -`; `[ ]` before all; `a + b + c` from the left (D implies it, "other order, other price"). `*` from the left as well.
96. **[read]** `a - b - c` -> allowed, from the left. "Beside each other they need parentheses" (W) can be read to forbid it; D's reason (`+` beside `-`) doesn't touch it.
97. **[read]** `a*b - c + d` -> refused at the second sign: they are beside each other in one sum.
98. **[read]** `else a + 1` takes all that follows; `(if …) + 1` is refused like `… + if …`: the pages say "as an operand", brackets don't help.
99. **[read]** An `if` as operand of the other operations (`divmod`, `shl` …) and on either side of a comparison -> refused too (the evaluator does). W's list lacks both. Before `is` and as an argument, field or content it may stand.
100. **[read]** `=` between two questions, `a < b < c`, brackets around a question, `and`, `or` -> refused; for `and` with the advice "write two guards".
101. **[read]** `t [i]`, `f (x)` with a blank -> the same as without.
102. **[read]** `007` -> refused; `1.5`, `-3` with their own sentence.
103. **[read]** `* divmod shl …` without `edition 4` -> refused where they stand, as D shows. A call with the wrong count of values, `f()` -> refused at the call.

## J. Which fault is the first?

104. **[!]** "Only the first fault is named": first by what? -> Hidden signs, then other signs, then the form of the lines, then names, choices and counts together (there the topmost line), then missing lines, then the 400 signs, last `order of` and `select`. A wrong name in line 2 is hidden by a wrong bracket in line 9. Two readers that agree on each fault alone still name different lines here; compare only texts with one fault.
105. The line of a fault that spans lines -> where the wrong sign stands; if something is missing, the last line that was read; for a value that is inside itself, the constant; for wrong counts on the left of rules, the later line.
106. A text beyond the machine (stack, size of a number) -> refused at line 1, since no line is at fault.
107. A document of more than 8,000,000 bytes -> written all the same; the evaluator judges.
108. Invalid UTF-8 -> `cli.js` refuses at the first bad line.
