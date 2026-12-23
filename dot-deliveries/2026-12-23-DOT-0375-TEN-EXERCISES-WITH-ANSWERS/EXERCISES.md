# Ten exercises in Edition 3

Begin after the newcomer [Run it], [Write a program], [Read a record], [What the messages say] and [Edition 3 sheet]. Use those pages rather than re-learn their terms here. All tasks use the draft a3b-pair profile, plain starts copied from first.json. Each is about one new idea. Keep each start on its own; record your predicted result and, where asked, price before running. A result, a stopped ending, a refused start and a failure are not interchangeable.

Use either the route in Run it or the Linux reference record for final prices. Each expected result below is a check to work toward, not proof. If you use an already-built evaluator directly, this command is for a copy with batch mine and start first (change the key if you rename them):
`./evaluator mine/first ordinary program-stdin "$(wc -c < my.json)" < my.json > record.jsonl`.
Read each record before overwriting it. For the small inputs listed in exercises 2–4 and 6–8, sample ample allowances W10000/C1000 are convenient (not a proved bound for arbitrary inputs); use the specifically prescribed allowances in 1,5,9 and your deliberate stop in 10.

---

## 1. Say the price first
Given: copy [first.json] (x + 2). Change input to 3; if adding a new pool entry, give it a new value, not a second name for an existing value. Keep x + 2 unchanged.
Task: predict the result, the bits of inputs/result, the actual price of the addition and the work/construction paid by the whole run. Set the two allowances to exactly your prediction.
Check: result 5; the last priced step leaves zero on both allowances. Make the prediction before the run. If it stops or leaves more, inspect the record.
Hint: the entry and the two reads each pay separately, as in Read a record.

---

## 2. Only one branch
Given: a unary main and literal six, the order choice already built in.
Task: return the larger of the input and 6. Write one compare, then a case_of. Return 6 when input is less; otherwise return the input. Use separate local sites where needed.
Check inputs: 2 → 6, 6 → 6, 9 → 9. Count which sites run in each; predict the whole price for input 6 before running.
Hint: order.0 means less; the else is a continuation, not an additional operation.

---

## 3. A loop with a base
Given: a definition sum(n) and unary main(x) calling it with x. Whole numbers only.
Task: sum from 1 to n by a definition that calls itself. At n=0 return 0; otherwise obtain the result of sum(n−1) and add n to it. This is an ordinary returning call (the outer addition still waits), not an imperative loop or a replacement of the current call. Use compare then case_of as in Write a program.
Check inputs: 0 → 0, 1 → 1, 3 → 6. In input 3's record, count how many calls were paid, and say why it terminates.
Hint: in the nonzero branch subtract 1 only after the test; the returning call can be an operand of add. Count the initial main call separately.

---

## 4. Go through a tuple
Given: main(p) receives a tuple; walk(t,i) has two parameters. main starts walk at index 0.
Task: sum the fields by walking their positions: stop with 0 when i equals length(t), otherwise get field i, add the sum of the rest, and increase i by 1. All fields in this exercise are whole numbers.
Check: empty → 0; ⟨2,5,2⟩ → 9; ⟨1⟩ → 1. Count the get visits in the second run; equal field values still occupy different positions.
Hint: use length and get with distinct child sites; tuples in the pool contain names, not inline values. Use the existing empty tuple if present.

---

## 5. A proper stopped ending
Given: your successful start from exercise 1, exact allowances you found.
Task: make three copies: reduce W alone by 1; reduce C alone by 1; reduce both by 1. Predict the last price requested, both deficits, and total paid, before running. Then restore the ample allowances.
Check: work, construction, work are the three stop axes in order; the addition is never paid in the stopped runs, but earlier charges remain. Read the last private-event line.
Hint: deficits are missing amounts, not debits; work is checked first. Each two-bit operand is 2 or 3, so their sum is in 4…6 (exactly three bits); in this example construction is known even if work stops before digit access.

---

## 6. First matching rule
Given: definition pick(p), main calls it. Built-in option choice.
Task: with ordered rules instead of root, match option.1(v) and return v; otherwise match anything and return 0. Use a local with the matched variable name. Now remove the second rule in a separate copy.
Check: option.1(7) → 7; none → 0; plain 7 → 0. Without the second rule, plain 7 ends with failure; the call stays paid. Explain why placing the catch-all first never reaches the option rule.
Hint: the sheet gives rule variable names and the con pattern. If removing a rule, remove any site only that rule used.

---

## 7. A certificate, not a search
Given: a tuple ⟨n,q⟩ of exactly two whole numbers. q claims n is twice q. Use pool values truth.1(empty) and truth.0(empty) (one each).
Task: write main to obtain n at index 0 and q at index 1 using two lets. Compare q+q with n and return the true case for equal, false otherwise. Do not search for q.
Check: ⟨6,3⟩ → truth.1(⟨⟩); ⟨6,2⟩ and ⟨7,3⟩ → truth.0(⟨⟩). Why does the middle result not establish that 6 is odd?
Hint: a let binds its value to the site's name; returning a pool literal is cheaper than constructing an equal case.

---

## 8. Why a yes is right
Given: exercise 7 checker. Now q claims n is three times q. The input is still exactly two whole numbers.
Task: keep the two lets and replace the sum by (q+q)+q. Check that the comparison only returns true on equality. Write a four-line proof in words: what was obtained, what the arithmetic gives, what the equal branch implies, why that proves a yes is right. Name the different conclusion warranted on false or stopped.
Check: ⟨6,2⟩ → true; ⟨6,1⟩ → false; ⟨7,2⟩ → false; ⟨0,0⟩ → true. Don't infer anything about other input shapes from this proof.
Hint: a witness is a particular q, not a claim that every q is right.

---

## 9. Give a bound before running
Given: the fixed arrangement from exercise 8: entry, two lets each obtaining a field by local input + literal index + get; compute (q+q)+q with three local reads of q; read n once; compare; one result literal. No other paid sites. Both input numbers have at most b binary digits, b≥1.
Task: count the fixed work, bound the widths of the two sums, then bound the work of each addition and comparison using the sheet. Give any justified finite pair of allowances as a formula of b, not a guess from sample runs.
Check by setting your predicted allowances for b=3; use ⟨6,2⟩, ⟨7,2⟩, ⟨7,7⟩. Every run must return normally under the bound. Compare the actual pairs to your bound, and say why testing three examples doesn't prove it.
Hint: indices 0 and 1 each have one bit; (q+q) has at most b+1 bits and (q+q)+q at most b+2. Use the larger bound for all arithmetic operands if simpler.

---

## 10. Write a checker of your own
Given: the previous tools. Choose a property of a small admitted input and a certificate a different person could supply. A good subject has a finite obvious check, explicit meaning of yes, wrong witnesses you can design, affordable inputs and a short paper proof.
Task: make one checker (not a solver), predict at least one valid and two wrong-witness inputs and one deliberately stopped ending. Run them; explain in words why a yes proves the stated property under your input assumptions. Say what you don't know if a certificate is rejected or allowances run out. Give a price bound or note the missing premise.
Five ideas: a claimed total of a tuple; a claimed maximum of a nonempty tuple; an adjacent-order/“sorted” certificate for a tuple; a quotient-and-remainder certificate for division by a fixed positive small number; a certificate that a proposed tuple has the same field-by-field values as another.
Check: choose and state your own expected results before running. For the paper proof, use a small invariant over positions if you loop. 
Hint: begin with a certificate you can check by a direct procedure, not a problem needing a general solver or arbitrary fractions.

[Run it]: https://github.com/Gregory-Cross/LoomLang/blob/dafa665b82c3c08d9456db8734aed7fe509691dd/cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/RUN.md
[Write a program]: https://github.com/Gregory-Cross/LoomLang/blob/dafa665b82c3c08d9456db8734aed7fe509691dd/cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/WRITE.md
[Read a record]: https://github.com/Gregory-Cross/LoomLang/blob/dafa665b82c3c08d9456db8734aed7fe509691dd/cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/RECORD.md
[What the messages say]: https://github.com/Gregory-Cross/LoomLang/blob/dafa665b82c3c08d9456db8734aed7fe509691dd/cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/MESSAGES.md
[Edition 3 sheet]: https://github.com/Gregory-Cross/LoomLang/blob/dafa665b82c3c08d9456db8734aed7fe509691dd/cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/SHEET.md
[first.json]: https://github.com/Gregory-Cross/LoomLang/blob/dafa665b82c3c08d9456db8734aed7fe509691dd/cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/first.json
