# The text form, exactly

PROPOSED. For whoever writes a second reader, and for the day when the rule for names is fixed. The page for writers is `WRITE-TEXT.md` of the delivery; the grammar is [03-GRAMMAR.md](03-GRAMMAR.md). This page says what those leave open, for the tool **with my patch**. SOURCE: the tool's code.

## 1. Names of sites

`place(E, way)` names the expression E. The **way** begins as `body` for the text after `=`, and as `rule-0`, `rule-1`, … for the lines of a definition by rules. The **name** of E is: the word after `let`, for a let; the name the writer put in front (`small:…`); for a guard `way-if1`, `way-if2`, …; else the way itself. Its parts get `name` + a step as their way:

| E | Steps |
|---|---|
| `let x = V`, then R | V: `-is`. **R keeps the way of the let**, and the count of guards |
| guard `if Q then T`, then R | question: `-look`, T: `-then`. **R keeps the way of the guard**, and the count |
| `if Q then T else F` | question: `-look`, `-then`, `-else` |
| `case S`, arms | S: `-look`; arm `c.2`: `-2`; `-else` |
| a comparison in a question | is itself the part `-look`, an operation `compare` with `-left`, `-right`; in `S is c.1` it is S |
| `+ - *` and the operations with two operands | `-left`, `-right` |
| `f(…)`, `<…>` | `-0`, `-1`, … |
| `c.1(V)` | `-in` |
| `t[i]` | t: `-of`, i: `-at` |
| `length(t)` | `-of` |

Each guard of one run of lines counts, also one with a name of its own; every new part begins a new count at 1. No clash is mended: if a name is taken by another site or a parameter, the text is refused. One exception: if both operands of an operation have the same given name (or are lets of the same name) and are the same expression, they are one site, listed twice. A name longer than 400 characters is refused; so are an empty name, one with a dot, and `entry`.

`name:` in front of an operand takes the item after it with its `[ ]`, but no `+ - *`: `s:x + 1` names `x`, `s:x[0]` names the field, `s:(x + 1)` the sum. At the start of a block it may stand before `if` and `case`. An expression has one name at most; a `let` (also in brackets) takes no other.

## 2. Expressions

- `= < >` give one arm with number 1, 0, 2 and "then" in it, the else-part as the rest. `!= >= <=` give one arm with number 1, 0, 2, with the **else-part in the arm** and the then-part as the rest. `is c.k` is like `=`, `is not c.k` like `!=`.
- A case without brackets, `truth.1`, is a value of the pool with the content ⟨⟩. `<>`, `<a, b>` and `c.1(…)` in an expression are built. In the arms of `case` and after `is`, `c.1` fits any content; **on the left of a rule it fits only ⟨⟩**.
- A word is, in this order: a name of the definition (parameter or rule's variable, let above, content of an arm); else a constant. If it is both, it is refused. `const x` is always the constant or a label of the pool made so far. `'x'` is never a constant; it is a name of the definition. It may also be the written name in full, such as `'r0.v'` for a rule's variable.
- A let may have the name of a variable of its rule, or of a content that holds here, only if written with quotes; then the plain name means the let. The name of a parameter it can never have, for that is taken. A content may not have the name of a let, content, parameter or variable that holds here. A constant may have the name of any of them; only a word that could mean both is refused.
- An `if` or `case`, also at the end of a let, can't be an operand of `prim`, `length` or `[ ]`.
- Operations: `compare` and `length` always; `* divmod shl shr and or xor` need `edition 4`. All these words, and `let if then else case of is not const`, are reserved as names, unless quoted.

## 3. Lines and columns

- An item begins in column 1; nothing inside an item does. The indentation of a line is the column of its first sign.
- A block's next part (after a let or a guard) follows `;`, or begins a line in the column where this let or if (or its `name:`) began.
- A part inside another (after `let x =`, `then`, `else`, `->`) that begins a line stands further right than the *indentation* of the line that holds the `let`, the `if` (for `then`), the `else` or the arm. If it begins in the same line, no `;` may end anything in it outside brackets.
- The first arm of a `case` begins a line, further right than the indentation of the line of `case`, or follows `;`. Further arms begin lines in the same column, or follow `;`.
- `else` stands behind something in a line, or begins a line in the column of its `if` (or its `name:`), or, if this `if` came right after an `else` in the same line and without a `name:`, in the column of that `else`. It belongs to the nearest `if` that still waits for one; if the column doesn't fit, it is refused and not given to an outer `if`. `if` right after `then` in the same line is refused, also with a `name:`.
- `+ - *` may begin a line, if it stands further right than the indentation of the line where this sum or product began. `(` of a call or a case, and `[`, never begin a line. Inside brackets such a line may begin anywhere but in column 1; the rules for blocks, arms and `else` hold there too.
- Parts may stand inside each other 250 deep at most.
- Blanks between a name and `(` don't matter, but for `is c.1(v)`: there they must touch.

## 4. Characters

First all signs are read, from top to bottom: in each line first the hidden characters (Unicode C and Z but the blank; U+034F, U+115F, U+1160, U+17B4, U+17B5, U+180B–180F, U+2800, U+3164, U+FE00–FE0F, U+FFA0, U+E0100–E01EF), then the signs from left to right. CR LF counts as a new line. A byte order mark is refused in line 1. Bare names are `[A-Za-z_][A-Za-z0-9_]*`. A case is a name, `.`, digits without a blank between. Numbers, and the digits of a case, have no zero in front, binary digits neither, and no letter, digit or `_` right behind. A reserved word before `.1` needs quotes. `0b110` stands only right after `=` of a constant, not inside a tuple or a case, the highest digit first. A quoted name has no backslash and no `"`.

## 5. The lines around the definitions

| Line | Gives | Default |
|---|---|---|
| `edition 3`, `edition 4` | `profile` `a3b-pair`, `a4-pair` | 3 |
| `entry f` | `program.entry` | `main` |
| `choice c 3` | `declarations`, a list of pairs `["c",3]` in the order of the text | |
| `input V`, `grant W C` | `admissions` `{"input": label of V}`, `grant` `{"W":…,"C":…}` | none |
| `start b s` | `batch`, `start` | `mine`, `program` |
| `select f s 1` | `selection` | the entry, `"entry"`, 1 |
| `builtin k1 k2 …` | `builtin_pool`, constants | empty |
| `rules f(p, q)` | makes f a definition by rules with these parameters | |
| `order of f(): s1 s2 …` | the order of the sites of f; all of them, no commas | |
| `order of definitions: …`, `order of program: …`, `order of document: …` | the order of the members in each definition (`parameters root sites`), of `entry definitions`, of the top | |

They may stand anywhere, each of `edition entry input grant start select builtin`, and each `order of`, once. Without `=`, as here; `input = 5` is refused, `'input' = 5` is a constant.

A definition is by rules if its first line has a case on the left, or after a line `rules`. Then its parameters are `p1`, `p2`, …, or those of that line, and further lines may stand anywhere in the text. Otherwise a second line with this name is refused. Variables are read as `f.r0.v`, contents of arms as `f.SITE.b0` (the number of the arm as written), lets as `f.SITE`, parameters as `f.x`.

## 6. The document

Without `input`, `grant` and `start` it is only `{"program","declarations","builtin_pool","pool"}`, in this order. With one of them both `input` and `grant` are needed, and it is `batch, start, context, pool, admissions, offered, grant, declarations, program, selection, builtin_pool`. `offered` is `["input"]`. The context is `{"admission":"A0","admission_map":"M0","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":…},"export":"b","program":"P0","schedule":"no-external-interruption","scope":"serial-root"}`. `program` is `entry, definitions`, a definition `parameters, root (or rules), sites`, a rule `patterns, body`. Definitions stand in the order of their first line.

**Sites** stand in this order: E itself, then its parts as in the table of section 1, from top to bottom and left to right, but for an if or guard with `!= >= <=` or `is not` **the else-part before the then-part**. So a let stands before its value, and the value before what follows.

**The pool** begins with all constants in the order of the text, under their names; then the values that have no constant, in the order in which they are met: definitions in order, sites in order, then `input`. A value without a constant has as label itself, written out: `7`, `truth.1`, `option.1(5)`, `<1, 2>`, `<>`, without the names of constants, a choice in quotes if its name needs them. Its parts come before it. Values that a constant contains and that have no name are met after all constants have their place, when that constant is filled in. A number is a number; written `0b110` it is `["natural",3,"011"]`; the rest `["tuple",[labels]]`, `["case",choice,count,number,label]`. Two constants with one value are refused.

## 7. Which fault is named

1. A sign that can't be read (section 4): the first in the text.
2. Form: the first place, reading from the top, where the text can't go on. The line is that of the sign found there, or, if the item ends there, that of its last sign. If after a guard or a let the item ends, or `)`, `]`, `>`, `,` follows, or anything that begins no line, the line of that `if` or `let` is named; a new line in a wrong column is named itself. A `case` without an arm in the right place: the line of the `case`, or of the arm if it only stands too far left. A word alone in column 1: its line. In this pass fall also: a name used twice at the head, a rule for a definition that has none, a line that stands twice, a reserved word as a name, the number of operands of an *operation*, two contents on the left with one name, the number of parameters of a rule, a comparison with a second one behind it, an unbracketed `;`, two arms with one number, arms of two choices or behind an `else`, a second name for one expression (line of the outer name), a depth over 250.
3. Constants: two with one value, unknown ones, choices in them.
4. The definitions in their order, in each first the choices on the left of the rules, then each expression before its parts: what a name means, taken names, declared choices, number of values of a call, operations of edition 4, an if as an operand (line of the operation). "Its parts" go in the order of the sites (section 6), so an else-part can come before the then-part. A let: a taken name, then its value, then "means something already". A `case` that leaves out a case and has no `else`: after its parts, at its line. A definition with a line `rules` and no other: at that line.
5. The entry (line of `entry`, or 1; if it has rules or not one parameter, its own line), `builtin` (line 1), a missing `input` or `grant` (line 1), choices in `input`, then `order of`.

The line of a part is that of its first sign, but for `+ - *`, a comparison and `[`: there that of the sign itself.
