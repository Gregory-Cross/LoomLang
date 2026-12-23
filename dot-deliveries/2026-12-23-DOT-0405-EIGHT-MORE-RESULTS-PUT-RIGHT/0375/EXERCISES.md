# Ten exercises

*Can I do it myself?*

Read [Run it](RUN.md), [Write a program](WRITE.md) and [Read a record](RECORD.md) first, and keep [the sheet](SHEET.md) open. Each exercise has one new idea. The [answers](ANSWERS.md) hold every result, price and proof; look there after you have tried.

For each exercise, copy [first.json](first.json) or your last start, change it, and write down the result you expect, and the price where it is asked. Then run it, using the standalone Linux companion or the integrated newcomer browser page when available. Here the command is

```sh
python3 -B run_example.py my.json --evaluator /path/to/evaluator --lock /path/to/shared/build.lock --record my-record.jsonl
```

The command prints the table of paid steps and the public ending; use a fresh record filename for each run. The integrated browser page shows steps and prices but no record; that lane was not rerun here. A `grant` of `{"W": 10000, "C": 1000}` is plenty for the inputs in exercises 2 to 4 and 6 to 8. Don't write a value twice in the pool: if the input is a value the program already uses, let `admissions` name that entry.

## 1. Say the price first

- **Given:** first.json, x + 2, with 3 as the input.
- **Task:** write down the price of the addition and of the whole run. Set `W` and `C` to exactly that.
- **Check:** the result is 5, and the last step leaves [0, 0]. If the run stops or leaves more, look in the table for the step whose price you missed.
- **Hint:** entering the program and the two reads cost 1 work each. 2 and 3 have two binary digits.

## 2. Only one branch

- **Task:** give the larger of the input and 6. Use one `compare` and one `case_of`. Before you run input 6, say its price.
- **Check:** 2 → 6, 6 → 6, 9 → 9. Which sites are in the table each time, and which are missing?
- **Hint:** `order.0` means less. The last part of `case_of` is taken when no branch fits; `case_of` itself costs nothing.

## 3. A loop

- **Given:** `main(x)` calls `sum(x)`.
- **Task:** `sum(n)` gives 1 + 2 + … + n: 0 if n is 0, else n + sum(n − 1). The loop in [times.json](times.json) has the same form.
- **Check:** 0 → 0, 1 → 1, 3 → 6. For input 3 the table has four lines with the step `call`: one in `main`, three in `sum`. Why does the loop end?
- **Hint:** subtract in the second branch only. The call can be an operand of `add`.

## 4. Go through a tuple

- **Given:** the input is a tuple of whole numbers. `main(p)` calls `walk(p, 0)`.
- **Task:** add the fields. `walk(t, i)` gives 0 if i is the length of t, else field i + walk(t, i + 1).
- **Check:** ⟨⟩ → 0, ⟨2,5,2⟩ → 9, ⟨1⟩ → 1, ⟨5⟩ → 5. For ⟨2,5,2⟩ the table has three lines with the step `get`.
- **Hint:** the empty tuple is `["tuple", []]` in the pool. ⟨2,5,2⟩ names the entry `two` twice. Each read of `t` or `i` is a site of its own.

## 5. Stopped

- **Given:** your start from exercise 1 with its exact allowances.
- **Task:** make three copies: `W` less by 1; `C` less by 1; both less by 1. For each, say before the run which allowance is named, what the addition asks for, how much is missing, and what is paid in all.
- **Check:** work, construction, work. The addition is never paid, the steps before it are. The record's last line but one is the step that could not be paid: compare its members `requested` and `deficits` (those of the line itself, not the ones inside its member `fragments`) with what you wrote. (The browser shows only the allowance that is named.) Then put the exact allowances back: 5 again.
- **Hint:** `deficits` says what is missing, not what is paid. If both fall short, work is named, and both are in `deficits`.

## 6. The first rule that fits

- **Given:** `main` passes its input to `pick(p)`, a definition with `rules` in place of `root`.
- **Task:** the first rule takes `option.1(v)` and gives v; the second takes anything and gives 0.
- **Check:** `option.1(7)` → 7, `option.1(5)` → 5, `option.0(⟨⟩)` → 0, the plain number 7 → 0. Now remove the second rule in a copy: the plain 7 ends with `No rule fits`, and the call is paid. What would happen if the second rule stood first?
- **Hint:** [the sheet](SHEET.md#choosing) has such a definition. If you remove a rule, remove the sites that only it used. `r0` and `r1` count the rules in the order written.

## 7. Check, don't search

- **Given:** the input is ⟨n, q⟩, two whole numbers. The claim is "n is even", and q is the certificate: somebody says that n is twice q.
- **Task:** name the two fields with two `let`, compare q + q with n, and give `truth.1(⟨⟩)` if they are equal, else `truth.0(⟨⟩)`. Don't look for another q.
- **Check:** ⟨6,3⟩ → `truth.1(⟨⟩)`; ⟨6,2⟩, ⟨7,3⟩ and ⟨5,3⟩ → `truth.0(⟨⟩)`. Is 6 odd because ⟨6,2⟩ was rejected?
- **Hint:** the pool can hold both answers, such as `["case", "truth", 2, 1, "empty"]`. This `let` computes (x + 1) + (x + 1); its site is `y`, so `main.y` stands for x + 1. A second `let` can stand where `twice` stands here.

```json
"root": "y",
"sites": {
  "y": ["let", "next", "twice"],
  "next": ["prim", "add", ["x1", "o"]],
  "x1": ["local", "main.x"],
  "o": ["literal", "one"],
  "twice": ["prim", "add", ["y1", "y2"]],
  "y1": ["local", "main.y"],
  "y2": ["local", "main.y"]
}
```

## 8. Why a yes is right

- **Given:** your program from exercise 7. Now q says that n is three times q.
- **Task:** compute (q + q) + q instead. Then prove on paper, in about four sentences, that n is three times q whenever the answer is `truth.1(⟨⟩)`. What do you know after `truth.0(⟨⟩)`, and what after a stop?
- **Check:** ⟨6,2⟩ and ⟨0,0⟩ → `truth.1(⟨⟩)`; ⟨6,1⟩, ⟨7,2⟩ and ⟨5,2⟩ → `truth.0(⟨⟩)`. Your proof should say where it uses that n and q are whole numbers, and which branch gives the yes.
- **Hint:** follow the run: what was read, what was added, what was compared.

## 9. A bound before the run

- **Given:** the program of exercise 8, with these priced steps and no others: entering; two fields (each: read the input, read the position, `get`); three reads of q and one of n; two additions; one comparison; one answer from the pool. Both numbers have at most b binary digits, b ≥ 1.
- **Task:** give two formulas in b, for work and for construction, that cover every such input. Say why they do.
- **Check:** everything but the additions and the comparison costs 16 work. For b = 3 no bound below 128 work and 11 construction can be right, since ⟨7,7⟩ costs that; 160 and 11 is good enough, and far more is careless. Run ⟨6,2⟩, ⟨7,2⟩ and ⟨7,7⟩ with your allowances for b = 3, and ⟨64,86⟩ with those for b = 7: no run stops. Why do four runs not prove the bound?
- **Hint:** q + q has at most b + 1 digits, (q + q) + q at most b + 2. For the work you may use b + 2 for every number.

## 10. A checker of your own

- **Task:** choose a claim about a small input, and a certificate that somebody else could give for it. Write the program that checks it, and doesn't search. Try one right certificate, two wrong ones, and one run that stops. Prove that a yes is right, and say what the input must look like for your proof. Say what you don't know after a rejected certificate and after a stop. Give a bound for the price if you can.
- **Ideas:** the total of a tuple; its largest field, with the position where it stands; that a tuple is in order; quotient and remainder of a division by 3; that two tuples are equal.
- **Check:** write down your results first. Choose the wrong certificates on both sides: one too small, one too large. A checker that says yes to one of them is wrong; four right answers don't prove it right.
- **Hint:** for a loop, say what is true each time `walk` is called with i. A position outside the tuple, or a wrong kind of value, gives none, `option.0(⟨⟩)`: neither yes nor no.
