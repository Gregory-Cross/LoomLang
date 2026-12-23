# What can go wrong when a definition by rules is compiled

Written before any file of the compiler (`compiler/m2/machine`, `compiler/m2/runtime`, `compiler/m2/integration`) was opened.
Read so far: `compiler/m2/editions/E3/EDITION.md`, `reference/ocaml/README.md`, `reference/ocaml/PROGRAM-INPUT.md`, `compiler/README.md` and the messages of commits 49c09ddd and ab2a4884, which name a few design points (a kept frame at a jump, the refusal of a definition whose rules may all fail).
All of these are INFERENCE: worries, not findings. The last column says what a program must do to show the fault.

| No. | Worry | What shows it |
|---|---|---|
| W01 | Heads tried in another order than written, or a later fitting head preferred | Two overlapping heads before the catch-all, an argument that fits both |
| W02 | A self-jump goes to the body of the rule just chosen, or tries again from the rule after it, not from rule 0 | A loop whose argument changes so that an earlier rule fits next time |
| W03 | The tag test looks at the number and forgets the choice name | `a.0` against `b.0` with equal numbers |
| W04 | The tag test looks at the name and number and forgets that a tuple or a natural is no case | Natural or tuple argument under a constructor head |
| W05 | An empty child list is taken as "any payload", so `con c 0 []` fits `c.0(5)` | Such a payload that is not the empty tuple |
| W06 | The empty-payload test compares a reference with the seeded empty tuple but misses an empty tuple formed in the run | Form the empty tuple, wrap it, match it |
| W07 | Wrong `payload_depth`, or wrong `reason` ("non-case", "different-tag", "non-empty-payload"), also at the depth below the constructor | Failures at depths 0, 1, 2, 3 |
| W08 | Wrong `failing_position`: counted from zero, or that of the last parameter | Failure in the second and third argument |
| W09 | Variables bound before the mismatch in one head stay bound or are not listed in `discarded_bindings`, or are listed in another order | Head `(x, con ...)` that fails in the second place |
| W10 | A variable gets the outer value and not the part, or the part one level off, in a deep pattern | Deep heads whose variable is then read and returned |
| W11 | Two rules use one variable name; the slot of one is read in the body of the other | Same names in different places in different rules |
| W12 | Names that look alike (`x`, `x0`, `x_0`, `X`, names with a hyphen or other UTF-8) become one C name, or a name is a C word | Such names as variables, definitions, occurrences |
| W13 | Self-call that permutes the parameters or the rule's variables writes one before it has read it | `f(x,y)` calling `f(y,x)` |
| W14 | The frame kept at a jump keeps bindings of the earlier rule, so a value lives too long or is dropped twice | Long loops with formed values, a stop within them |
| W15 | `bound_at_prefix` of a rule variable is that of an earlier activation after a jump, or is the call's ordinal and not the prefix | Read rule variables after jumps |
| W16 | `argument_paid_event` / `argument_origin` lost for a variable that lies inside a bare none | A bare none given to a ruled definition, matched as `option.0` or bound |
| W17 | Activation numbers and visit counts drift, since a jump gives a new activation without a new frame | Jumps and ordinary calls mixed |
| W18 | A call in the body of a rule that isn't in tail position is compiled as a jump | Self-call as an operand, as an argument, as a let's initializer, as an analysis subject |
| W19 | A self-call in tail position under a let or a branch inside a rule body isn't seen as a jump, or its nested binders are not released | Tail self-call within let and case_of in a rule |
| W20 | A waiting call returns to the wrong rule body, or the caller's rule variables are overwritten by the callee (recursion that isn't a tail call) | Recursion `add(1, f(n-1))` that reads a rule variable after the return |
| W21 | Shared values: the same reference in two arguments or twice in one tuple; releasing one ticket frees both | Same local twice in a call, in the head taken apart twice |
| W22 | Taking a part out of a value that only the argument holds, then releasing the argument first | A freshly formed case that only the call holds |
| W23 | A refused ruled call must write "unreached" and phase "WorkCheck"; an interrupted one must write no line at all | Grants one short at ruled calls, all three hooks there |
| W24 | A rule that no run can select (after the first all-variable head) isn't resolved, so a fault in it is missed, or its sites are missed as selection | Faults and selections in dead rules |
| W25 | The all-variable head is accepted only if it is last, or accepted when it repeats a variable | Catch-all in the middle, repeated variable |
| W26 | The compiler takes a definition whose rules may all fail, since each rule looks complete alone, or refuses one that has a catch-all | Heads that together cover a choice without a catch-all |
| W27 | The compiler reasons that heads cover all cases of the declared choice and forgets values of another choice or kind | A complete set of tags, argument a natural |
| W28 | Case numbers at the edge (31, 32, 63, 64 bits), choices with a count beyond the machine word | Tags near 2^31, 2^32, 2^63, 2^64 |
| W29 | Naturals beyond 64 bits as bound parts, as arguments, as an analysis ordinal's neighbour | Pool numbers of 65, 128, 200 bits |
| W30 | Many rules: a table of fixed length, or a line longer than a buffer, when 40 or more heads are rejected and all their accesses and bindings printed | A definition with 60 rules, the last one fits |
| W31 | Many parameters or deep patterns: fixed arrays for bindings | 12 parameters, patterns 12 deep |
| W32 | The `accesses` of a rejected head: header read repeated or left out when two heads look at the same place | Several heads on the same deep argument |
| W33 | `meaning_manifest`: `head_coverage` or `possible_effects` wrong for definitions that nothing calls, or in the wrong order | Several ruled definitions, called and uncalled, names whose UTF-8 order differs from the written order |
| W34 | Definition without parameters: every call to it is a document error, and with rules the empty head is a catch-all of zero variables | Uncalled ruled definition with no parameters |
| W35 | An analysis on a rule variable inside a rule body: binder names `f.r0.b0` for a branch and a variable read the same | Occurrence `r0` with branch 0 and rule 0 variable `b0` |
| W36 | A nested failure: let inside a rule inside a branch, a stop there must cut the open subjects from the inside out | Ruled call as an analysis subject, one-short grants inside |
| W37 | Mutual recursion between ruled definitions taken as a jump (it must be an ordinary call), or a frame limit met early | f calls g in tail position, g calls f |
| W38 | The last producer of an argument: a value that comes back from a ruled call that jumped must name the caller's call event | Result of a looping ruled call used as an argument, a field, a subject |
| W39 | Selected event inside a later activation: the visit counts over activations, not within one | Selection with visit 3 inside a loop |
| W40 | The two build modes differ: a check that only one has, or a different order of steps | Both modes on every program |

What is compared: whole standard output byte for byte, the exit code, and for a tool error only that both refuse with exit 2 (the diagnostic's text isn't fixed by the edition when several faults stand in one document).
