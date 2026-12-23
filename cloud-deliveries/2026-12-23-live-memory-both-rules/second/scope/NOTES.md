# Places read in two ways, or guessed

No ambiguity was found in what V, R, growth, room, the order of the checks or `largest` mean.
All points below are about the document's encoding or a rule left unsaid.
Reading only: E3 itself was not consulted, though the text says "Where it differs from E3, E3 holds".

## A. Two readings that can change a run

1. "`["natural",w,s]` with s the w binary digits of the number", with "bits(x) is the binary length"
   and "a and b are the widths of the operands". If leading zeros are admitted, the width of
   `["natural",3,"100"]` (the number 1) is 3 (w as written) or 1 (bits of the number).
   Chosen: always bits(x). L-f doesn't say such a numeral is refused before entry.
   Separates: `m(x) = tuple(x)` with that input: W = 1+1+3 = 5 or 1+1+1 = 3.
2. "`patterns`:[…]" and "Pattern `["var",x]` matches everything." It isn't said that the n-th pattern
   belongs to the n-th parameter, nor that a rule matches only if all its patterns do.
   Chosen: position by position, all must match.
   Separates: f(p,q) with patterns [var a, var b], body a, called on (1,2): 1, or 2 if paired otherwise.

## B. Encoding guesses (a wrong one fails to load rather than giving another answer)

3. "`pool` maps labels to a numeral, `["natural",w,s]` with s the w binary digits …". The comma can
   put `["natural",w,s]` in apposition (that is what a numeral is) or start a second alternative
   (a bare JSON number or that form). Chosen: both accepted.
4. "Its members are numerals and not strings" (grant): a JSON number, or `["natural",w,s]` if point 3
   is apposition. Chosen: both accepted. The same for counts in `declarations`. Case and branch
   numbers j are taken as JSON numbers.
5. "s the w binary digits of the number, the lowest first": a string "01" or a list [0,1].
   Chosen: both accepted.
6. "`offered` has one handle": a list with one handle, a bare string, or an object with it as key.
   Chosen: all three accepted.
7. `builtin_pool` is named only in the list of refusals, and IFACE.md calls it an extra member.
   Can a literal's label name it? Chosen: if it is an object, its labels are looked up after those of
   `pool`; otherwise it is ignored.
8. "`["local",binder]`": the full name (`d.p`, `d.l`, `d.s.bn`, `d.rn.x`) or the part after `d.`.
   Chosen: the full name, since "the binder of parameter p is `d.p`".

## C. Clear on a second reading, but easy to get wrong

9. "2m more if a = b": a and b are widths, not the numbers. Comparing 2 with 3 costs the extra 2m = 4
   (W = 2+2+3+16+1+4 = 28). A reader who takes "if a = b" as "if the numbers are equal" gets 24.
10. "A stop at "commit" comes before that" is said only for a jump. For an ordinary call by rules with
   no matching rule and a stop at its "commit", interrupted or failure? "At the scheduled visit … the
   run ends: … "commit" after the payment" gives interrupted, as chosen; the failure comes later.
11. "An analysis is counted too, but when it starts". Since a stop at an analysis is refused before
   entry and it has no event, that count can't be seen in IFACE.md's answer.
12. "A let evaluates the initializer, binds, and evaluates the body": whether a let is counted as
   visited isn't said (it has no price, so no). It can't be seen either.
13. "The none … of an analysis": for an outside subject the else is not taken even if there is one.
   L-b's "If the else is taken" and L-f's "also where there is an else" agree on this.
