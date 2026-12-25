# What a start document says: my rules, before Written.lean was opened

SOURCE: `compiler/m2/editions/E4/EDITION.md` (E4-a "What the reader takes", E4-d, E4-e), E3-a and E3-d of `E3/EDITION.md`, `reference/ocaml/PROGRAM-INPUT.md` at Git name `c1f40aeb` (on main the file has only a block on `a4-pair` more, which changes no rule for documents). Written before any file of `claude/cloud-2026-12-24-file-to-program` was opened; only the list of its file names was seen. The same rules as a program: `checks/page.py`.

*Says*: a document has at most one meaning. A rule below either fixes a part of that meaning or takes the document away from the set (then it says nothing).

## Text

| No. | Rule |
|---|---|
| T1 | At most 8,000,000 bytes, white space included. No byte order mark. |
| T2 | The bytes are: blanks, one object, blanks. Nothing after. The outermost value is an object. |
| T3 | A blank is 0x20, 0x09, 0x0A or 0x0D and nothing else (no 0x0B, 0x0C, 0xA0). Blanks may stand between any two tokens, none inside a numeral or `null`; inside a string a space is a letter of it. |
| T4 | A string is `"`, letters, `"`. No byte below 0x20 (tab and LF too), no backslash at all. 0x7F is allowed. Its meaning is its bytes: two spellings of é differ. |
| T5 | The bytes of a string are strict UTF-8: no overlong form, no surrogate (ED A0..BF), nothing above F4 8F BF BF, no stray or missing continuation byte. Every scalar value is allowed, U+FFFE too. |
| T6 | A number is `0` or a digit 1-9 followed by digits. No sign, point, exponent, leading zero. Its meaning is the natural number, without a bound. |
| T7 | `null` is the only word. `true`, `false`, `nullx` never. |
| T8 | An array: `[` `]`, or values separated by one comma. No comma at the end. The order counts. |
| T9 | An object: `{` `}`, or members `string : value` separated by one comma. No name twice, compared by bytes, at any depth, also in objects whose names are data. |
| T10 | At most 64 arrays and objects open at one place, the outermost and empty ones counted. |

## The members

| No. | Rule |
|---|---|
| M1 | Top: exactly `batch start context pool admissions offered builtin_pool grant declarations program selection`, in any order. |
| M2 | Context: exactly `admission admission_map build descriptors export program schedule scope`; descriptors: exactly `canonical hash profile`; `export`="b", `scope`="serial-root", `canonical`="K0", `hash`="H0"; the rest strings. |
| M3 | `profile` is one of three names that E4 speaks of. a3a/a3b with one of the seven operations: document error. Under a3a an analysis or a definition by rules is a ground. |
| M4 | `grant` has no member but W and C, each a number. A missing one is a ground, not zero. |
| M5 | `schedule` is `no-external-interruption`, or an object with exactly `selection`, `after` (one of three words), `cause` (any string). The site of an object's selection must be there and have an event, and its visit is not 0. **The run of such a document is another run**: it can stop. A statement on what a file's run does must say which case it speaks of. |
| M6 | `selection` is [string, string, number]. For the ordinary observer it changes nothing; for linked-exact it can be a ground. |
| M7 | The order of the members of an object means nothing, except as noted: the pool, admissions, definitions, sites and declarations are maps. |

## Values

| No. | Rule |
|---|---|
| V1 | A pool entry is a number, `["natural",w,s]`, `["tuple",[labels]]` or `["case",choice,count,number,label]`. |
| V2 | In `["natural",w,s]` s has exactly w ≥ 1 characters 0/1, the **lowest first**; the last is 1, but `["natural",1,"0"]` is 0. So `["natural",2,"10"]`, `["natural",0,""]` and `["natural",2,"110"]` are errors. |
| V3 | A label means the value of its entry, through the labels inside. Every label used must be there; no value contains itself. |
| V4 | No two labels hold equal contents, in whatever spelling: `6` and `["natural",3,"011"]` together are an error. Unused labels count. |
| V5 | A case carries its own count; whether the choice has that count, and whether its number is below it, are grounds, not errors. |
| V6 | `admissions`: handle to label. `offered`: exactly one handle. The input of the entry is pool(admissions(offered[0])). A handle that isn't there is a ground; a mapping to a missing label is an error, used or not. |
| V7 | `builtin_pool`: list of labels that are there, repetition allowed. It adds roots for grounds and for names, no meaning for the result. |
| V8 | `declarations`: object or list of pairs; the choices of the program are these and option 2, order 3, truth 2. A second declaration of one name, or of a built-in, is a ground. No mark `. ( ) , ⟨ ⟩` in a declared name. |

## The program

| No. | Rule |
|---|---|
| P1 | `entry` names a definition that is there, has a `root` and exactly one parameter. |
| P2 | A definition: `parameters` (list of distinct names), `sites`, and exactly one of `root`, `rules`. A rule: exactly `patterns`, `body`. |
| P3 | Names of definitions, sites, parameters, pattern variables: not empty, no dot. No site and no parameter is `entry`. No parameter has the name of a site of its definition. Choice names, labels, handles: any. |
| P4 | Forms: `local` b; `literal` label; `call` name, sites; `let` first, body; `tuple` sites; `case` choice, number, site; `case_of` subject, choice, [[number, site]…], site or null; `prim` op, [l, r]; `length` site; `get` site, site. Nothing else, no other length. |
| P5 | op is one of `add sub compare mul divmod shl shr and or xor`; the left is the minuend, the dividend, the number shifted. |
| P6 | Every site stands at exactly one place under the root or a rule's body, but the two operands of one `prim` may be one site. A site on no path is an error, so there is no cycle. |
| P7 | Binders: `d.p` a parameter; `d.l` the let at site l, holding its first; `d.s.b<i>` the branch at **written position** i of the analysis at s, from 0, not the branch for alternative i; `d.r<i>.<x>` the variable of rule i, from 0. |
| P8 | Scope: a parameter only in a definition with a root; a let's binder in its body, not in its first; a branch's in that branch, not in subject or else; a rule's variables in its body, which sees no parameter. A local must name exactly one binder in scope: two binders with one written name, both in scope, are an error. |
| P9 | A call names a definition that is there, with as many arguments as it has parameters, at least one. |
| P10 | A pattern: `["var",x]` or `["con",choice,number,[]]` or `["con",choice,number,[pattern]]`. With `[]` the payload must be the empty tuple. A variable twice in a head: a ground. Number of patterns other than of parameters: a ground. |
| P11 | The order of rules and of branches is as written. The first rule that fits is taken. |
| P12 | Forbidden members: `admission_mode rule_mode guard_mode reading fixture_key statement result_maps` and the rest; `conditions`, `result_check` in a definition. |

## The start and the allowance

| No. | Rule |
|---|---|
| S1 | The start that a document fixes: its program (entry, definitions), the value of the offered handle, W, C, the choices, the schedule, the profile. |
| S2 | The run has an answer only if there is no ground (E3-d) and no screened operand (E4-d). |
| S3 | W first, C second, wherever the two become a pair. |
| S4 | The labels of the record (batch, start, context strings, names of pool values) are part of the document's record and no part of the result. If a theorem leaves them out it must say so. |

## Where I would look first in somebody else's rules

1. The digits of a value: lowest first, the top digit, the count w.
2. b<i>: position or number of the branch.
3. Scope: a let in its own first; a parameter in a rule.
4. A label that stands twice, or two equal values: is it refused, or does the rule take the first?
5. W and C the wrong way round; a missing one taken as 0.
6. The schedule: taken as always `no-external-interruption`?
7. The operand order of `sub`, `divmod`, `shl`, `shr`, `get`.
8. Things that the page forbids and the rules let through without a word: extra members, a site on no path, more than 64 open, over 8,000,000 bytes, a repeated name. For a statement "if the reader accepts, then the document says" they do no harm to its truth, but a reader of the rules alone would take the document for a good one.


## The rules as a program, before the comparison

`checks/page.py` was run on the 895 documents of edition 4's set (`python3 checks/set.py ROOT`): all 713 that get an answer from one observer have a meaning by my rules; 136 of the 182 that both refuse are document errors by my rules, each with the rule's number. The other 46 have a meaning, and are refused for several grounds or by the screen (INFERENCE; not yet looked at one by one).
