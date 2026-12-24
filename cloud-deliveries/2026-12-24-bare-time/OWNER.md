# Where a compiled program's time goes

**For the owner. Nothing is decided.** Normally a compiled program writes its record, and that takes 97 % of its time. This page looks at the other 3 %: what a run costs if it writes **no** record.

**In short:** exact prices aren't what makes us slow. The formulas for them take 1 % of the time. What takes long is the care around each step, and that the C compiler is told not to optimise.

## Where the time goes

Six programs, two inputs each, most of them one to six seconds long. Average of the twelve runs:

| | Share of the time |
|---|---:|
| computing with the numbers (almost nothing with small numbers, almost everything with very long ones) | 33 % |
| carrying out each payment | 23 % |
| keeping account of which values are still needed | 21 % |
| asking whether enough work and construction is left | 8 % |
| everything else: calls, choices, memory, prices, the start | 15 % |

Some of it buys nothing. The allowance is kept as text and read again, digit by digit, each time somebody asks what is left. The length of a sum is found one binary digit at a time.

**How far could it go?** I wrote one of the programs by hand in C, with exactly the same payments. It takes a hundredth of a second where ours takes three seconds: some 300 times less.

## Three changes

How long a run takes, if today it takes 100:

| | Without the record | With the record | What it costs |
|---|---:|---:|---|
| **1.** Count in larger steps, read the allowance once, stop clearing what is empty | about 70 | 100 | about 100 lines, and somebody else must read them |
| **2.** On top of 1: let the C compiler optimise our library, only for runs without a record | about 42 | 100 | 5 lines |
| **3.** The same setting also for runs with a record | – | about 57 | few lines. But the checks of the finished Windows program are made for today's setting and must be done again |

With long numbers 1 and 2 bring more: down to 33 and 20. The setting helps with the record too, because writing the record is also work of our library.

Records, answers, prices and endings stayed the same in every comparison, at least 1,600 runs for each change. The proof about our compiled programs needs no change, but the tests of what it takes for granted must be run again.

## Would I do them now?

- **1 and 2: only if you want runs without a record at all, and then yes, after edition 4 is frozen.** With the record nobody would notice them.
- **3: not now.** There is a finished proposal that writes each line of the record once instead of twice. It brings 100 down to about 64: a little less than change 3, but without touching the setting. It should come first.
- **More: no.** Even after 1 and 2 the program by hand is some 150 times faster. To come closer, the compiler would have to write different programs, and those would need a new proof. Speed isn't our first aim.

**What you give up in a run without a record:** the list of steps. You get answer and price, but nobody can check them step by step; such a run is a claim and no evidence. It is good for trying many inputs quickly and then making the record of the few that matter. That question, yes or no, is on the owner's page of the branch `claude/cloud-2026-12-24-short-run`, and so is the proposal named under 3.

*For the team: change 1 is patches 1, 2 and 4, change 2 is patch 5; patch 3 brought too little.*
