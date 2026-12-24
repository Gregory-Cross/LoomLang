# How should people write Loom? A second opinion

I didn't write the tool. I read all of it, wrote my own rules for names before I opened it, and had a second reader built from the page.

**The six questions are the right ones. Two things are missing, and two costs are wrong.**

| Question | First session | I say |
|---|---|---|
| **1.** Part of the edition, or a tool beside it? | tool | The same |
| **2.** One official form? | one | The same |
| **3.** Names that nobody writes | "the way from the nearest name you gave" | **The same rule.** I had come to it on my own. But decide on *all* names the tool makes, not only those of the parts: it also names numbers, inputs and runs, and these too stand in the files. And the rule stood nowhere in full, only in the program; [now it does](EXACT.md) |
| **4.** `-` never goes below 0 | yes | The same. It is the sign most likely to be regretted: a mathematician reads 3 − 5 as −2 |
| **5.** The signs `<a, b>`, `t[i]`, `truth.1` | cheap to change | Take them, but **not quite cheap**: `<` and `>` serve twice, so a later "x > 1" as a value inside a tuple will need brackets |
| **6.** Only Latin letters without quotes | yes | The same |

**Missing, number 7: does a text say which form it is written in?** I would promise today: *a text that says nothing is form 1, for ever; whatever changes later gets a line "form 2".* That costs nothing now. And it takes the fright out of question 3: a wrong rule for names then means keeping an old rule beside a new one, not another file for every old program. The same promise covers `-`, the signs, and new words such as `min` that somebody has already used as a name.

**Missing, number 8: what happens to texts that a person can misread?** The tool took some where the lines say one thing to the eye and another to the tool. I have mended the seven kinds that I found; it now refuses them. My lean: when in doubt, refuse. Allowing more later breaks no program, forbidding later does.

**What the other page says too mildly.** "Someone has to look after it" now means two programs, one for the PC and one for the browser, which must always agree. There is a test for that. If you do nothing, nothing breaks; that is still true.

**What I don't know.** No person has written with it. My two test writers were language models again, and both were right at once. Give it to two or three people before you call it final.

**My lean in one sentence:** take the mended form as a provisional tool, fix the rule for names together with the promise about "form 1", and let people write with it.
