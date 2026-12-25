# For the owner

Three programs of the shelf now can say before the run how much they will cost at most: the one for Pell equations (10, for edition 4), the refutations (23) and the polynomials that are never negative (25). It is proved, for right evidence and for wrong, for every question that you can type in. One question of 10 is left out: a row with more or fewer than three numbers.

**The outside model's proofs hold.** I built those that are used from nothing, and the shelf's own check found nothing assumed. But two of the three caps were far too high to be of use. For Pell with d = 109 the cap was 279 million where the run pays 31,877; for d = 9949 it was 76 million times too high, and `run.py` wouldn't have allowed it. So I tightened both. Now the caps are about two to eight times what right evidence costs in most cases; for huge numbers in Pell's equation it can be twelve times. For evidence that is refused at once the factor is larger, since the cap has to cover the case that all of it is read.

**What you get.** `python3 examples/run.py 23-refutation --cap` prints the number and the theorem behind it, and runs nothing. It works for 09 and 13 too; for the other programs it says that it has none. The three pages show how to work the number out by hand; six readers who knew nothing of Loom, all language models, got it exactly right.

A second, tighter cap for 25 came from the outside model meanwhile, with a short form for a pocket calculator. For a² + b² + c² it is still ten times ours, and the short form sixty times, so I kept ours.

**What it doesn't promise:** seconds, memory, how long the record gets, or that the evaluator follows the rules. The last is tested, not proved.

**One thing you'll notice:** the three inputs of 23 and the second of 25 allow less than their caps. They run through all the same, because they pay less. I left them as they are.

**The question:** may the five patches go in, on top of the whole list that is in already? My advice is yes. They change no program, no price, no decided line and no allowance. No person has read the 5,000 lines of new proof; Lean has checked them, and the statements are written out in the shelf's list, about a page for the three.
