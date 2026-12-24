# Before I looked at the trial: what a run without its list must say

Written and pushed before I opened `trial-no-record.patch`, `MEASURED.md`, or the trial's own checks. I had read `REPORT.md` of `compiler-hour` and the task card, so I knew three things: the trial has about ten lines, 97 % of the time is the record, and answers and prices agreed in 863 starts.

Read at the base with the eight patches of `guard-exit` in it (SOURCE below means that tree).

## 1. What our pages say

| Page | It says (SOURCE) | So (INFERENCE) |
|---|---|---|
| DESIGN §15.9 `[decided]` | "A *run record* consists of the lines written by the run, the exact start document and a small file of fingerprints called the *run sheet*." Together they identify program, input, fuel and build, and give the output | Without the lines there is **no run record**. The start and the fingerprints alone are two of three parts |
| DESIGN §15.9 `[proposed]` | The record "does not require a permanent log of every debit" | A later design could have a shorter record. No decided sentence gives one today, so we may not call our output a short *record* |
| DESIGN §4.1, §5.1 | Evidence is a derivation, a run record or a counterexample | Our output is **not evidence** |
| DESIGN §4.1 | "A note is not evidence, and no licence can cite one" | The design already has the word that we need: a **note** |
| DESIGN §13.7 `[decided]` | "gives(f, v, w)" follows from a run of a build of the *evaluator* | A compiled run doesn't settle it, not even with a full record. That needs an agreement |
| DESIGN §8.10 `[decided]` | Agreement needs every request, the outcome and the use. "Incomplete" is the rest, "a match of requests and outcome with use not checked" too | Equal answer and equal price are **incomplete, never agreement** |
| DESIGN §7.12 `[proposed]` | "A build relies only on runs it made or replayed itself" | Whoever gets a note and wants to rely on it makes the record |
| Edition 4, E4-e | "A run that meets [a limit] is *incomplete*: it writes neither the line that it can't make nor any later one" | A run that writes no line is no complete run in the page's sense |
| Edition 4, E4-f | "Exit 0 claims a whole answer. A short answer with that claim is a difference" | **An image without a record must not end with exit 0.** Otherwise our own judge has to call it wrong, and it would be right |
| Edition 4, E4-f | "all bytes written on standard output must agree with the beginning of the expected record" | Nothing of the short output may stand on standard output. An empty output agrees with every beginning |
| Edition 4, E4-e | "Exit 2 is a refusal only if a line on standard error begins with `refused:`, `program:`, `document:` or `reader:`" | No line of ours may begin so, unless it is a refusal |
| DECISIONS | has the decision of §15.9, and nothing on a run that keeps no lines | No decision forbids it, and none allows it |

**Is it a run of the language?** Two things hide in the word.

- *What happens in the machine* is a run in the sense of the edition's rules: each site is reached, priced and paid, or refused.
- *What is left behind* shows none of it. For everybody but the machine it is **a claim about a run**: "this start, with this program, gives this answer at this price". The claim is exact, and the full record can refute it. Until somebody makes the record, its status is unknown.

I would say it this way: **a run without a list is carried out like a run and counts like a claim.** "It is a run of Loom" without the second half would be wrong.

## 2. What the output must hold

So that nobody takes it for more than it is:

1. Its **first line** says that it is no record and no evidence. Not a footnote, and it must survive when somebody copies three lines out of it. So the word stands beside the answer too: "claimed answer", not "result".
2. It has another **shape** than a record: no JSON lines, no `kind`, no `public-projection`. A program that reads records must stop at its first byte.
3. It doesn't come on **standard output** and not with **exit 0**.
4. It says **what it doesn't show**: which steps were taken, that the prices were right, that the evaluator agrees.
5. It is **complete or visibly cut**: a last line of its own, with a count or a digest of the lines before it. A digest guards against accidents and no liar; we must say so.

So that somebody else can ask for the record later and compare:

6. The digest of the **exact start document**, and its length. The start holds program, input, allowance and planned stop. Name and labels of the start aren't enough: edition 4 says that they establish nothing.
7. The **program** by its own digest too, so that two starts of one program can be seen as such. It is *implied* by 6 as long as the start is at hand.
8. The **observer**, the **profile** (edition 4: `a4-pair`) and the limits of the build that can change the ending: the bound on open calls.
9. The **build**: digest of the C texts, or of the executable, or both. An image can't well hold a digest of itself, so whoever starts it has to add this.
10. **How it ended**, one word from a fixed list, and for every ending but an answer the **place**: site and visit. Without a list nobody sees the place, so the note has to say it.
11. **Answer** and **price**: what was paid, what is left. Paid + left = allowance, a check that costs nothing.
12. **Cheap counts** of what happened: committed steps, values formed. They cost one addition each and make it harder for a wrong path to agree by chance. (PROPOSED: to be tried, whether they are there already.)

What it can't hold: a digest of the record. For that the record would have to be made, and that is the cost we want to save. This is a real loss, and the note must not hide it: two runs that take different steps to the same answer at the same price look alike.

## 3. What I expect, to be held against the work

- The name: **run note**, or *note of a run*, for the output. For the run: *a run without a list*. Not "short record", "summary", "receipt" or "quick run". INFERENCE: "fast mode" would make the full run look like the slow one.
- It can stand **wholly beside the edition**: exit neither 0 nor 2, nothing on standard output. Then edition 4 calls it an incomplete run whose bytes agree with every beginning, and that is just what it is.
- The dangerous case is a full record that *isn't* asked for because the note looks good enough. The default and the exit code have to work against that, more than the words.
- Places where I expect the trial to be wrong: a refusal shows no place, a planned stop looks like an answer, a stack or memory guard looks like a refusal, and a cut output looks whole.
