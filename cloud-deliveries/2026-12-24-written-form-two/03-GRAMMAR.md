# The grammar, from the tool's code

SOURCE: `Reader` and `Program.item` in `tool/loomtext.py` at `88662c21`. **M** marks what [my patch](mend/README.md) adds. `[ ]` at most once, `{ }` any number of times, `|` or; signs of the language stand in quotes.

```text
text      = { item }                                     each item begins in column 1; nothing else does
item      = NAME "(" [pattern {"," pattern}] ")" "=" block          a definition, or one of its rules
          | NAME "=" (BINARY | constant)                            a constant
          | "edition" (3|4) | "entry" NAME | "choice" NAME NUMBER | "input" constant | "grant" NUMBER NUMBER
          | "start" NAME NAME | "select" NAME (NAME | "entry") NUMBER | "builtin" {word}
          | "rules" NAME "(" NAME {"," NAME} ")" | "order" "of" NAME ["(" ")"] ":" {word}
pattern   = NAME | CASE ["(" pattern ")"]
constant  = NUMBER | NAME | CASE ["(" constant ")"] | "<" [constant {"," constant}] ">"

block     = "let" NAME "=" block NEXT block
          | [NAME ":"] "if" question "then" block ("else" block | NEXT block)      with else, or a guard
          | [NAME ":"] "case" sum ["of" NAME] arm { arm | ";" arm }                the first arm on a new line or after ;
          | sum
arm       = (CASE ["(" NAME ")"] | "else") "->" block
question  = sum ("=" | "!=" | "<" | "<=" | ">" | ">=") sum | sum "is" ["not"] CASE ["(" NAME ")"]   (NAME not after not)
NEXT      = ";"  or a new line in the column where this let or if began

sum       = product { ("+" | "-") product }              only one of the two signs in one sum
product   = item1 { "*" item1 }
item1     = NAME ":" item1 | atom { "[" block "]" }
atom      = NUMBER | NAME | "const" NAME | CASE ["(" block ")"] | "(" block ")" | "<" [block {"," block}] ">"
          | NAME "(" [block {"," block}] ")" | OPERATION "(" … ")"

NAME      = letter or _ , then letters, digits, _  |  '…' with '' for one '         CASE = NAME "." digits
NUMBER    = digits, no 0 in front       BINARY = "0b" digits 0 1      remark = "#" to the end of the line
reserved  = let if then else case of is not const · compare length divmod shl shr and or xor
```

All signs that go on (`+ - *`) associate to the left. `(` after a name and `[` stand in the same line as what they belong to. An `else` stands behind something in a line; or it begins a line, in the column of its `if` or in the column of the `else` before that `if`.

## Can a text be read two ways?

**By the tool, no**: it never tries a second way. **By a person, yes.** The page promises "what belongs together begins in the same column", but the code doesn't demand the other half, that what belongs *inside* stands further right. All of these are taken and run (SOURCE: [results/look-alikes.txt](results/look-alikes.txt)):

| Text | What the tool reads | M |
|---|---|---|
| `case x`, arm `truth.1 -> case x`, and two more arms in the **same column** | the last two arms belong to the inner case | refused |
| `let a =`, then `if x = 0 then 1`, `2`, `a`, all in the column of `let` | a is the whole `if … 2` | refused |
| `if x = 5 then`, then `1` in the column of `if`, then `2` | then-part 1, rest 2 | refused |
| `let a = x`, next line in the same column `- 1` | a is x − 1 | refused |
| `let a = if x = 5 then 1; 2; a + 10` | the first `;` ends the 1, the second the let | refused |
| `if x > 1 then let a = x; if a > 9 then a else 3` and a line below | the else belongs to the second if. The tool refuses this very thing when the second `if` stands right after `then` | refused |
| `if x > 1 then q:if x > 9 then 1 else 3` | the same, slipped by with a name | refused |
| `s:x + 1` | `s` is the name of `x`, not of the sum | taken; the page should say it |

## Do two texts look alike and differ?

- `input = 5` is a **constant called input**, not the input; `edition = 4` leaves the program in edition 3. M: refused.
- Quoted names: `'é'` as one sign and as two are two names; so are Latin and Cyrillic `а`. M refuses signs that show nothing but count as letters or marks (U+3164, U+FE0F, U+034F and others). The page says "hidden characters everywhere"; that wasn't so. The two spellings of é stay **open**: refusing one would shut out old documents that have it.
- `DESIGN.md` says that two texts give the same document *only* by remarks, blanks, brackets and names of contents. Not so: `if x = 3` and `if compare(x, 3) is order.1`, a new line and `;`, the default lines `edition 3` and `entry main`, and a made name written out (`'body':(…)`) do too. Harmless; the sentence should go.

## What must be kept free today

| A later edition may want | Today | To do |
|---|---|---|
| new lines (`memory 64`, `use lib`, `form 2`) | a word in column 1 without `(` or `=` that isn't in the list is refused | **free.** Keep it so |
| integers | `-1` is refused everywhere; but `3 - 5` is 0 | the literal is free, **the sign `-` is taken**. With a `form` or `edition` line it can change its meaning for new texts |
| more operations (`pow`, `min`, `gcd`) | writers use these very names for definitions | a new word mustn't hurt an old text. PROPOSED: a word is reserved from the edition that brings it, by the text's `edition` line; a text without that line is edition 3 for ever |
| modules `lib.f(x)` | a `.` is followed by digits only | **free** |
| texts, division, other brackets | `" / % { } \| & ^ ~ ! ? @ $ \` are refused | **free** |
| sorts of parameters `f(n : nat)` | `:` is refused on the left; in expressions it names a part | free on the left |
| a comparison as a value, `let b = x > 1` | refused | mostly free. But `<x > 1, 2>` would close the tuple early: **the double use of `<` costs this**. It can be lived with if a comparison inside a tuple needs parentheses. The owner's page calls the signs cheap; this is the one that isn't |
| patterns for tuples and numbers, `f(<a, b>)`, `f(0)` | refused | **free**, and wished for: a mathematician writes them first |
