# The 22 sentences about C and the runtime, tried one call at a time

**The theorem's conclusion stands for its three texts, but not yet for the reason it gives: 5 of its 22 suppositions are false of the runtime as they are written, three of them in two ways.** Each fails only in an order of calls, or for a text, that the emitter never writes. A patch narrows them, and the proof goes through again with the same conclusion.

| Sentences | Verdict |
|---|---|
| the 11 about C | **true**: all 4,439 ways through the three texts, gcc and clang, with and without optimization |
| `r_begin`, `r_releaseResult`, `r_project`, `r_projectStop`, and `r_abandon` in texts without calls | **true** on 33,600, 4,583, 674, 15,410 and 23,146 states |
| `r_step` | **false** if a literal is read before the entry is paid, and if the list `written` names a row twice. Else true on 126,915 states |
| `r_release`, `r_move` | **false** for a value that was put in its cell before the entry. Else true on 20,607 and 12,357 |
| `r_clean` | **false** for that, and it has no bound: at i = length of the frame the call reads behind the array. Else true on 57,491 |
| `r_exit` | **false** for texts with another ending: a fault gives exit 2, and a memory guard is forgotten when another event is paid. True for the emitter's ending |
| `r_limit` | **true by definition only**: the runtime has no such variable, so it says nothing of the code |

The smallest state: on `x + 2`, read the 2, then pay the entry, then release the 2. Two calls that are right, and the third says "holder pair". All states: [03-verdicts.md](03-verdicts.md).

## What is open

1. **To decide, before the step to calls: exit 0 will not mean "the record is right" there.** A chain of 64 calls stops at the build's guard and still ends with exit 0. The theorem counts such a stop as a limit, and `r_exit` says that a limit never gives 0. Either that stop gets another exit, or the theorem excludes it by name. I lean to the second: the line itself says "stack guard", and no image changes.
2. **To take over:** the narrowed suppositions ([sentences.patch](patches/sentences.patch)), the comments for `a1.h` ([header.patch](patches/header.patch)), and the test ([test.patch](patches/test.patch), 11 s). None is reviewed by anyone else.
3. **A gap in the edition's test set:** if a planned stop after the commit is tested before the balance, an image pays with what it doesn't have, and all 434 documents still pass. One more start closes it ([07](07-ten-slips.md)).
4. **A near limit:** a sum with an operand of more than 65,059 binary digits is refused, since its line would be too long. The theorem is silent about such inputs.
5. **A trap for later emitters:** a function that returns its parameter's own cell makes a value that no call accepts. No text does it today ([08](08-next.md)).
6. NOT RUN: Windows, the pinned compiler, refused storage in the walks with calls. The sentences for the next steps aren't written in Lean. The clauses of the C standard are cited from memory.

## The ten slips

One call at a time finds 5, whole programs find 5; only 2 are found by both. Three are found only by single calls, two only by whole programs, one by whole programs and the test for calls, and two by nothing: a ticket's generation that isn't raised, and a missing look at a full count of owners. Both guard against states that no text brings.

## What no sentence names

For records only two things matter: the entry gives every value its owner, and nothing may be paid after a refusal. Both are about order, and the emitter's order gives them. The rest is in the whole line (names, ordinals, the last debit) or in the account of storage ([04](04-what-no-sentence-names.md)).

## Where to find it

| Part | File |
|---|---|
| 1 | [01-functions.md](01-functions.md), pushed before I opened `Assumed.lean`; [02-side-by-side.md](02-side-by-side.md) |
| 2, 3 | [03-verdicts.md](03-verdicts.md) |
| 4, 5, 6, 7 | [04](04-what-no-sentence-names.md), [05](05-the-c-sentences.md), [06](06-comments-and-test.md), [07](07-ten-slips.md) |
| 8 | [08-next.md](08-next.md): 17 sentences more, tried on 58,357 calls with no difference left; five conditions came out only by trying |

Everything was run with gcc 13.3 on Linux, a part of it also in the development build and with the sanitizers for addresses and undefined behaviour, without a difference. The scripts in [tools](tools) take the tree, a folder for images and the texts of the first delivery from `LOOM_TREE`, `LOOM_WORK` and `LOOM_TEXTS`. SOURCE: all numbers are from the [logs](logs), except the Lean build, whose result stands in [03](03-verdicts.md).

Lessons: let the calls come in every order that the suppositions allow, not in the order that the program uses; whole programs could never have shown these five, because the emitter always writes the good order.
New ideas: PROPOSED · let `a1_single.py` run whenever a file in `compiler/m2/runtime` changes (compiler/m2/development) · add the start with a planned stop after the commit at an event that can't be paid (editions/E3/tests) · keep a memory guard in a variable of its own, so that `limit` is something the code has (a1_runtime.c) · search supposed sentences of other proofs for their smallest counterexample in the same way before proving from them (reference/lean).
