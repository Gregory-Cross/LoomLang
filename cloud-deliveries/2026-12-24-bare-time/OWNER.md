# Where a compiled program's time goes

**For the owner. One page; nothing is decided. It is only about runs without their record.** With the record on, writing it takes 97 % of the time, and nothing on this page but the last line of the table is felt there.

**In short:** the exact prices aren't what makes us slow. Computing a price and checking it costs next to nothing. What costs is the care around each step, and a compiler setting that forbids the C compiler to tidy up.

## Where the time goes

Six programs, two inputs each, one to six seconds long:

| | Share of the time |
|---|---:|
| computing with the numbers | 33 % (0 to 97 %, the longer the numbers the more) |
| carrying out a payment: opening the step, booking it, closing it | 23 % |
| keeping account of who still needs which value | 21 % |
| asking "is there enough left?" | 8 % |
| everything else, starting included | 15 % |

Some of it buys nothing. The allowance is stored as text and read again, digit by digit, at every question. The length of a sum is found one binary digit at a time.

**How far could it go?** I wrote one program by hand in plain C, with exactly the same payments. It takes a hundredth of a second where ours takes three: about 300 times less.

## Three changes

Time of a run, if today's is 100:

| | Without the record | With it | What it costs |
|---|---:|---:|---|
| 1. count in larger steps, read the allowance once, no needless clearing (patches 1, 2, 4) | about 70; from 33 (long numbers) to 90 | 100 | about 90 lines, a second reader, new fingerprints for every compiled program |
| 2. let the C compiler optimise our library, for runs without a record only (patch 5, on top of 1) | about 42; from 20 (long numbers) to 51 | 100 | 5 lines. Such a run counts as a claim and not as evidence, so little rests on it |
| 3. the same setting for runs with a record too | – | about 55 to 60 | nearly no lines, but all checks of the finished Windows program are made for today's setting and would have to be done again |

Every record, answer, price and ending stayed the same in all comparisons, some 1,600 runs for each change. The proof about our C texts stays as it is. The trials that it leans on would have to be run again.

## Would I do them now?

- **1 and 2: yes, but only if you say yes to runs without a record.** That question is on the page of `short-run`. Without it they bring nothing. And not before edition 4 is frozen, since its install page checks the folder that they change.
- **3: no, not now.** With a record there is something better: write each line once instead of twice (`short-run`, second patch). It saves 36 % and leaves the setting alone.
- **More than that: no.** Even with 1 and 2 we stay some 150 times away from the version by hand. The rest would need a compiler that writes different, cleverer programs, and a new proof for them. That is a project, not a patch, and speed isn't our first aim.
