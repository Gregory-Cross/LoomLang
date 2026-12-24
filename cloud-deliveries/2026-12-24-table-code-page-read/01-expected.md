# What I would want proved

Written 2026-12-24T11:20:17Z, from `program.json`, the inputs and the answers alone. No proof, no page of the program and no report of its author was open. All of it is PROPOSED.

## Program 14, the changing table

Read off the program: a table with n levels is `leaf.0(v)` for n = 0 and else a tuple of four tables with n − 1 levels. A place is a `way`: four steps, or the end. The input is ⟨n, changes, places⟩, and the answer is the sum of what the places hold after all changes, beginning with zeros.

1. **Store, then look up at the same place:** the value stored. For every table with n levels and every way with n steps.
2. **Store, then look up at another place:** what was there before. 1 and 2 together make "the last value stored".
3. **The store keeps the shape:** a table with n levels stays one. Without this, 1 and 2 can't be used twice.
4. **The whole program:** for every n, every list of changes and every list of places with n steps each, the answer is the sum over the places of the last number stored there, or 0. "Last stored" must be defined on the *list of changes*, not through the tree, or the theorem says only that the program does what it does.
5. **Prices:** a lookup and a store, exactly, as formulas in n that don't depend on the table's contents or on the way; and the price of the whole run.
6. **The ending under any allowance:** enough means the answer, too little a refusal, and a schedule may interrupt. No fourth ending.
7. **Outside the table:** a way that is too short or too long ends in a failure, at a lookup and at a store. Which failure, and where.
8. **Wrong shapes.** I see from the rules: only the visited path is looked at. A tuple with five fields, a table that is deeper elsewhere, or a leaf that holds no number is read without a failure if the path is good; and a store rebuilds a five-tuple as a four-tuple, so the fifth field is lost silently. The page must say so.
9. **For somebody who copies `read` and `change`:** 1, 2, 3, 5 and 7 for *any program that contains these two definitions*, not for program 14 alone. A value stored need not be a number for that.

## Program 13 on edition 4

Read off the program: `xor` was "0 if equal, else 1", through `eq`; now it is the operation of edition 4. Nothing else differs. On two bits both give the same; on other numbers they don't (2 and 3: before 1, now 1; 2 and 5: before 1, now 7), and where an argument is no number either may fail.

1. **A yes means the least distance**, for any input: the rows are m words of n bits, no non-empty sum of rows is zero (or whatever the program calls the dimension), some non-zero word has d ones, none has fewer. Stated with definitions that don't mention the program.
2. **The same definitions as for edition 3**, word for word, or a proof that they agree.
3. **The same yes on both editions**, for any input, also one that isn't of the documented form. The same *answer* would be better; I expect it to fail or to be hard only where xor meets a number other than 0 and 1, and the program should have excluded those before.
4. **The price of one `xor`** on both editions, exactly. The price of the whole program I would like and don't expect.
5. **The claim "it is cheaper"** as a measurement with its inputs named, or as a theorem on the price of a run; never the first in the words of the second.
6. **A no** proves nothing about the code: the page must say it.

## For both

The theorem is about the program that the shelf holds, byte for byte after reading, and it ends at the reference semantics: not the compiled program, not the machine.
