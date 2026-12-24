# The rule by which the faults are drawn

PROPOSED, and fixed before any document of edition 4's set was read (the commit that adds this file holds no result). The program is [tools/draw.py](tools/draw.py).

1. **Texts.** *Evaluator:* `program.ml`, `json_in.ml`, `json.ml`, `nat.ml`, `core.ml`, `arithmetic.ml`, `driver.ml`, as the build stages them. *Runtime:* every `a1_*`, `a4_*`, `m1_*` and `live` file of `compiler/m2/runtime`. *Emitter:* `a1_emit.py`.
2. **Six classes,** those of the card. Comments and the inside of texts are never cut.
   - *order*: two neighbouring arguments or members of a list change places, `List.rev` is left out, the sides of an append change places
   - *bound*: `<` and `<=`, `>` and `>=` change places, a number is one greater, `Nat.one` and `Nat.zero` change places
   - *field*: one member of a record's line, or one assignment, is left out
   - *name*: a name or text gives way to the next other one of the same line
   - *price*: a sum, difference or product loses one term, anywhere, not only in prices
   - *case*: the two ways of a test change places, one half of a condition isn't asked, a guard is dropped, two neighbouring one-line arms change places
3. **Order.** All candidates of a class are sorted by the SHA-256 of a fixed seed, the language, class, file, line, old and new text.
4. **Taken** is the next one in that order until the class is full: 25 a class for the evaluator (150), 7 a class for the runtime and 3 a class for the emitter (60).
5. **Passed over,** with its reason in the list: (a) it doesn't compile; (b) the place can't be reached by any document of a4-pair, because the code belongs to another profile, to the probe, or to a message on standard error. Coverage (`ocamlprof`, `gcov`) only shows that a place is reached. Where no run reaches it, somebody reads the code and says why, or it is taken. A class without enough candidates gives the rest to the next class.
6. **Kept in the count:** a fault that changes nothing that a record shows ("no document can see it"). It has its own line in the list.
7. **Seen** by a set means that its runner's own `judge` says something else than *match* for at least one document and observer. For compiled programs the runner's rule counts, and an open account of the live record counts besides.
