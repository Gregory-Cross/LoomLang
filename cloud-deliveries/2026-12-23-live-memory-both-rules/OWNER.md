# How long does a name keep its value?

PROPOSED, for your decision. All numbers are INFERENCE, measured with both variants ([examples/results.txt](examples/results.txt)). They count digits, slots and reserved places, not bytes.

**The question.** The next edition gets a limit on how much may be alive at one moment. A program often gives a result a name and later doesn't need it any more. Does the result count until the part of the program where the name is valid ends (**scope**), or only until the last place where the name can still be read (**last read**)? Answers, prices and the order of steps are the same under both. Only the memory a program needs differs, and last read never needs more.

| Example | Scope | Last read |
|---|---:|---:|
| 1. Four sums in a row with a 64-digit number, each result named. Without names the same sums need 132 | 263 | 135 |
| 2. A recursion of depth 100. Each step makes a list of 20 entries, takes its length, then calls the next step | 5,401 | 2,728 |
| 3. Two sums, and the first name is never read | 133 | 69 |
| The same program with one read of the first name added at the end | 133 | 133 |

Often there is no difference: a loop that adds the numbers up to 1,000 needs 68 under both. In outside package 0356, 15 of 20 small programs were equal.

**My lean: last read.** The limit should say what a program needs. Under scope, giving results good names costs memory, without any upper bound on the factor, and people would rewrite clear programs to save it. Nothing is lost: the places are fixed by the text before the program runs, and a compiled program lets go just as often, only earlier.

**The best argument against it.** Scope can be seen by eye. Under last read, example 3 shows that one harmless added read can nearly double what a program needs, possibly far from where it then stops. And scope is the choice that can be taken back.

**What can change later.** From scope to last read: every program that fits still fits, but it takes a new edition, new expected records, and compiled programs built again. **What can't:** from last read back to scope. Programs that fitted would then be refused. So if you are unsure, choose scope and set the date for deciding again: before the release points of the compiled runtime are written.

**Your answer takes effect like this.** Scope: apply patches 1 and 2. Last read: also 3, 4 and the text patch. Both sets are ready. Each still needs the usual independent review.

## The other four questions

**What does a waiting call count?** The draft reserves all places that the text of a definition could ever need, so a recursion of depth 100 with a rare branch of 50 places needs 5,359, and 511 without that branch (last read). My lean is to keep this and to call it "reserved", because only a fixed size for each call can one day bound the stack of a compiled program. It can later be relaxed without breaking a program, but not tightened.

**Does the old number still count while the new one is made?** My lean is yes, since both exist for that moment. "No" would let a run hold up to about twice its limit without the record saying so. It can later be changed to "no" without breaking a program, but not back.

**May two definitions that call each other in last place use more memory with every turn?** Even and odd in turns up to 100 need 983 under scope and 410 under last read, and one definition with a flag needs 26 and 25, for about a third more work. My lean is to keep the rule for this edition and say so openly, because freeing such calls needs a proof about the frames of a compiled program that nobody has. Later all such calls can be made free without breaking a program.

**Does the last line show one number or its parts?** My lean is the sum and its two parts, values and reserved places, both taken at the moment of the largest sum. The two largest parts taken separately may belong to different moments, and then they don't add up. It costs two more entries in each record, and the text and patches here still show only the sum, so a yes needs a small addition.

## Where I disagree with the review

- It lists the runtime work mainly as a cost of changing. I agree with its lean, but I find the strongest point missing from its answer: only the choice of scope can be taken back.
- It says two dead names explain most of the 983 of even and odd. That is right (573), but it also means that last read answers more than half of the fourth question.
- For the last question it asks for "both parts". It must also be said at which moment.
- Its repaired proofs left one number undefined and one claim true for scope only ([VERDICTS.md](VERDICTS.md)).
