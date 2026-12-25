# A programming language with a price list, and no job for it

Ask a program whether there is a cheaper route. It searches, a time limit strikes, and the function returns `false`. Whoever called it reads: no, there is none. But nobody found that out. Somewhere on the way, "I stopped looking" became "no".

Loom is a small, unfinished language built around that difference. This is what it does, what is known about it, and what went wrong. The useful parts don't depend on using it.

## Three ways to end

A Loom program starts with an allowance. Each operation, such as reading a value, calling a function or adding two numbers, has a price from a fixed list. A few steps, such as choosing a branch, are free. If the run can't pay for the next operation, it stops before it and says so.

There are two currencies. *Work* pays for effort. *Construction* pays for what is newly built, such as the digits of a sum. Neither is seconds or bytes. By the rules, a run costs the same on every computer.

Only calls can keep a program going for ever, and every call costs at least 1 work. So every run ends.

Paying per step isn't new. Ethereum charges "gas" for each instruction, and running out is a defined outcome there too. What Loom tried to add is proof: for some programs, one at a time, it was proved what they cost on every input.

Here is an example. Three towns, three one-way roads: A to B costs 2, B to C costs 3, A straight to C costs 7. Somebody claims that the cheapest way from A to C costs 5, and hands over evidence: the route A, B, C, and a label for each town: 0, 2 and 5.

Think of the labels as heights. No road climbs more than it costs: 2 for 2, 3 for 3, and 5 for 7. To get from A to C you must climb 5 in all, however you wind. So every trip costs at least 5, and the route shows one that costs exactly 5. Three small comparisons rule out every cheaper trip, including those that nobody thought of.

A Loom program checks such evidence; it doesn't search for it. We ran it three times on this map:

| What it got | How it ended | What you know |
|---|---|---|
| labels 0, 2, 5 | accepted, for 6,966 work | the cheapest trip costs 5 |
| labels 0, 3, 5 | rejected, for 4,300 work: A to B climbs 3 and costs 2 | this evidence is bad; the claim may still be true |
| labels 0, 2, 5, but only 1,000 work | ran out | nothing, not even about the evidence |

Only the first line says something about the roads. A function that returns `false` for the other two has thrown that away.

## A price you can check by hand

The simplest example program adds 2 to a number. Programs are written as JSON, a plain data format, because Loom has no syntax of its own yet. This is its core:

```json
"sum":   ["prim", "add", ["left", "right"]],
"left":  ["local", "main.x"],
"right": ["literal", "two"]
```

Its price depends only on the lengths of the numbers in binary. Let a be the number of binary digits of the input, and p the number of binary digits of 2a + 8. For every input from 2 upwards:

**work = 4 · (a + p + 2)**

Take 3. In binary that is 11, so a = 2. Then 2a + 8 is 12, in binary 1100, so p = 4. The work is 4 · (2 + 4 + 2) = 32. The construction is the length of the answer: 5 is 101, so 3.

With 32 work and 3 construction, the program returns 5. With 31 work it pays 3, for starting and for reading two numbers. The addition costs 29, only 28 is left, and it stops. It doesn't return 0 or a guess.

For 1,000,000, which has 20 binary digits, the work is 112. (The inputs 0 and 1 cost 31 each.)

The formula comes from Loom's price for an addition, and that price was somebody's choice. But once the list is fixed, this is a theorem: for every number, an allowance that covers both prices gives the right answer and is charged exactly that, and a smaller one gives no answer. Testing can't show that, because there is always a next number. The proof was checked by Lean, a program that checks mathematical proofs.

For the route checker a formula was proved too, as an upper limit. It uses the number of towns, roads and route steps, and the largest number in the claim and the evidence. For our three towns it gives 14,750 work, about twice what the accepted run needed. It holds for every map, and for wrong evidence as well as right, as long as each town has its label. So you can set the allowance before you know whether the evidence is any good.

## What is proved, and what is only tested

Proved, about the rules of the language:

- Every run ends.
- A larger allowance never changes an answer that a smaller one already reached.
- The two price formulas above.
- If the route checker accepts, no trip is cheaper.

Only tested:

- That the software follows the rules. This goes for the evaluator, the program that runs Loom programs, and for the compiler, which is unfinished.
- That the rules in the proofs are the rules in the manual. For the proofs they were written out a second time, in Lean's language. That version was compared with the first evaluator on examples.

It is easy to quote the first list when somebody asks about the second. AI agents did nearly all of the work, under one person's direction, and no human wrote the code or the specification of this version. That is one more reason to keep the lists apart.

## A stranger builds from the manual

One test of the rules came from outside. A contributor called nnevess, working with an AI agent, wrote a second evaluator in another programming language. By their report the agent worked from the written pages and never read the source code of the first evaluator.

When you build from a manual, every vague sentence becomes a decision. Say that a name breaks two rules at once. Is that one error or two? The manual has to say, or the builder has to choose.

nnevess wrote down twelve such questions. Eight were settled by a new sentence in the rules. Four were already answered, in sentences that had been missed or misread. A second round, about the log that each run writes, gave ten more. The pages answered six of them, and four stayed open until the next version of the rules.

Then the two evaluators were compared, on more than 70,000 test runs of nnevess's own, and gave the same answers. That shows that two programs agree. It doesn't show that the manual is clear; the list of questions is what tested the manual. If you maintain a file format or a rule book, this is worth copying. Give a stranger the document, not the code, and ask for every place where they had to choose.

## What went wrong

The aim was new mathematics. The project looked for a mathematical job that needs Loom, and so far it has found none.

One trial took a Loom program that checks proofs of impossibility: these conditions can never all be true together. The same checker was written in Lean alone, without Loom. There, too, it was proved that a yes is right, and that the number of steps has a limit. It answered all six test questions. Loom gave the same answer on four. On the other two its log grew past a size limit of the test, so there was no answer to compare. Loom offers one price list for all programs and a log of every step. This job needed neither.

Another trial rediscovered an old identity with common tools:

(x² + y²)(u² + v²) = (xu + yv)² + (xv − yu)²

A short Python script tried 41 candidates for the last bracket, and one survived. An algebra program found the same one without any search. Six lines of Lean proved it for all whole numbers. Loom wasn't used, and wasn't missed.

There was a smaller mistake of the same kind. The project wrote its own judge, a program that checks finished Lean proofs a second time. Lean's makers had released tools for that ten weeks earlier, among them `lake comparator`. The judge was written without looking for them first. It overlaps with what Lean now ships. What stays useful are the checks around it, for example that a proof is about the very program in the example's file.

These trials are small. They don't show that no job for Loom exists. They came after the language, and they should have come before it.

## What to take from it

**Do the job first with what exists.** One real job, to the end, with ordinary tools. Write down what hurts.

**Build only against that list.** If nothing on it calls for a new language, that is a result, and a cheap one.

**Answer doubt with a trial.** Whoever doubts that a tool is needed should get the same job done without it, not a speech. The checker in Lean alone was such an answer.

**Before you build a safeguard for a system, look for the system's own.** We skipped that with Lean.

And for any program that can give up: let it say so. "No", "this evidence is bad" and "I ran out" are three different answers. Give them three different names, and no caller has to guess.
