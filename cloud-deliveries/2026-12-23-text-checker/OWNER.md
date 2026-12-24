# 9. For the owner

**Today** we can say: "We ran this compiled program on these inputs, and its record was the evaluator's, byte for byte." About the next input we can only hope. Some mistakes hide well: a loop that takes a little more room at every turn is right for 63 turns and wrong at the 64th. A place that is too small shows at one depth only. A stop at one particular moment can lose the last line.

**Afterwards** we can say: "This compiled program writes the evaluator's record on every input, with every budget, and at every stop, because its text was read from beginning to end and every line is the one that the program needs." The program need not run for that. Reading takes about a thousandth of a second.

**What that sentence rests on.** Three things that it doesn't check itself:
1. The runtime. That is the hand-written part that all compiled programs share. If it is right once, it is right for all. We now have a list of 21 sentences that say exactly what it must do, and we know which of them a test covers.
2. The C compiler, for which we have the other check, that of the machine code.
3. The computer: memory, the disk, the operating system.

And one exception: more than 64 calls that wait for each other. There the compiled program stops and says so. It doesn't write anything wrong.

**How sure is it?** The checker accepted all 1,108 compiled programs of the repository that fall into its part, and 1,000 programs drawn at random. 76 mistakes put in on purpose were all refused, among them 13 that no run of ours showed. An attacker who knew everything about it tried for 40 minutes. It found no accepted text that writes a wrong record. It did find two accepted texts whose program refuses every run, and some gaps at the edges. These are closed. The central argument, that a text with all the right lines does the same as the evaluator, step by step, for every number of turns of a loop, is proved in Lean and checked by the machine. The rest of the argument is on paper.

**What it can't do yet.** Programs with rules. The checker says so by name and doesn't guess. That is the next step, about one session of work.

**What I ask of you.** Nothing has to be decided now. When a second reader has gone through the checker, the question will be: should a build stop if the checker refuses a program? My advice is yes, after two weeks in which it only reports.
