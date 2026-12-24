# Which program was this? A page for the owner

**The question.** When a Loom program runs, it writes a record: line by line, what it did and what it paid. The record doesn't say which program ran, or on which input. It has only name tags that somebody typed into the start document. (The start document holds the program, its input and its two allowances.) But our design says, as decided, that every run record holds five things: the program, the input, the output, the allowances and the build, which is the software that ran it. Should edition 4 put this into the record before it is frozen?

**What I found.** Two different programs can write the same record, letter for letter. So can one program with the inputs 5 and 3,000,000. The lines show only what the run came to see. If somebody hands you a record, you can't work out the program from it. You need the start document.

**My choice: leave the record of edition 4 as it is. Do two small things.**

1. *Now:* one paragraph on edition 4's page. It says that the lines are one part of the run record, and that the start has to be kept with them.
2. *Beside the edition, on any day:* a small file for each run, the **run sheet**. It holds fingerprints (short codes worked out from a file's contents) of the start, of the record and of the build that ran. Start, record and sheet together hold all five things that the design asks for. This also works for edition 3, which can't change any more.

**Why not inside the record?**

- A fingerprint that a program writes about itself is only a claim. A forger can write it too. The real proof is to run the start again and compare.
- A translated program never gets to see its own source text. It could only copy a fingerprint that it was given.
- The build's fingerprint can't come from the build itself in a way that anybody should believe. So something beside the record is needed in any case.
- It would change every line that edition 4 has been tested on, and it needs a fingerprint method that you haven't adopted yet.

**What it costs.** The paragraph: one more small change to be read by a second person, together with the two that still wait for a reader. No price, no answer and no record changes. The sheet: a small script and a page, outside the frozen edition.

**The best argument against me.** Files get separated. Somebody will mail the record alone, and then it still says nothing about its program. That is true. But a fingerprint inside would only help them to *find* the start. They would still need it.

**What waiting costs.** Little. A later edition can add the fingerprints without touching older records. The records of edition 4 itself would never have them inside.

**If you say no**

- *No to the paragraph:* edition 4 is frozen as it stands. Nothing breaks. Readers have to find the warning in the guide for beginners, where it stands today.
- *No to the sheet:* everybody goes on keeping start and record together by hand, and nobody can see a mix-up without running again.
- *"I want it inside, now":* then the freeze has to wait for a new round of building and review. You would first have to adopt a fingerprint method. Then come new code in the evaluator and in translated programs, and new records for the 552 test programs.

**What you are asked**

1. May the paragraph go onto edition 4's page before the freeze?
2. Does "run record" in the design mean the lines *together with* the start and the sheet? Edition 3 already works that way, but no sentence of the design says so.
