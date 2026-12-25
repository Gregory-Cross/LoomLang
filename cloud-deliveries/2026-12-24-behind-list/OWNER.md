# For the owner: may the proofs start at the file?

PROPOSED. Half a page, one question.

**What we have.** For some of our example programs it is proved that they check correctly: if the program says yes, the claim is true. But that proof speaks of the program as it stands in Lean, the tool that checks our proofs. What really runs is a file. `run.py` writes the program and the visitor's question into it, and the evaluator reads it. Between the two there was a gap: did the proof speak of the same program and the same numbers as the file?

**What is new.** For five programs the gap is closed: the sum (03), the double (06), the prime (08), Pell's equation (10) and the distance of a code (13). We wrote down in rules what the letters of such a file mean. Then it is proved, for every file that carries one of these programs: if the rules lead to a yes, the claim is true of the numbers in this file. For the sum it is the number itself that is proved right.

**What it doesn't say.** Not that the visitor's own question is in the file; one can look. Not that our evaluator keeps to the rules; that is tested on thousands of files, not proved. And no person has read the new rules, about 200 lines, against the page of edition 4. Language models have, three times.

**What it costs.** Nothing changes in the language, its prices, its answers or the examples. The check of the proofs takes about a minute longer. One thing got stricter: Lean's reader now refuses files of more than 8,000,000 bytes, as the page always said and the evaluator always did.

**My advice: yes.** It makes the strongest thing that we claim a little stronger and much clearer, and it can be taken out again without a trace.

**The question: may these proofs go into the main branch, and with them three plain sentences on the public page of the examples that say what is proved and what isn't?**

The sentences are in [04-SENTENCE.md](04-SENTENCE.md). With a no, everything stays as it is; the other delivery, the run without its list, goes in all the same.
