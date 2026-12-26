# A programming language with a price list, and no job for it

Ask a program whether there is a cheaper route. It searches, a time limit strikes, and the function returns `false`. Whoever called it reads: no, there is none. But nobody found that out. Somewhere on the way, "I stopped looking" became "no".

Loom is a small research language that keeps the two apart. AI agents built nearly all of it, under one person's direction. This is what it does, what is known about it, and what went wrong. The lessons don't need Loom.

## Three ways to end

A Loom program starts with an allowance. Each operation, such as reading a value, calling a function or adding two numbers, has a price from a fixed list. A few steps, such as choosing a branch, are free. If the run can't pay for the next operation, it stops before it and says so. It keeps a log of what it did and what each step cost.

There are two currencies. *Work* pays for effort. *Construction* pays for what is newly built, such as the digits of a sum. Neither is seconds or bytes, so a run costs the same on every computer.

Only calls can keep a program going for ever, and every call costs at least 1 work. So every run ends.

Paying per step isn't new. The blockchain Ethereum charges "gas" for each instruction, and running out is a defined outcome there too. Research on programming languages has treated cost as part of what a program means. Loom's agents went on to prove, for some programs, one at a time, what they cost on every input.

Here is an example. Three towns, three one-way roads: A to B costs 2, B to C costs 3, A straight to C costs 7. Somebody claims that the cheapest way from A to C costs 5, and hands over evidence: the route A, B, C, and a label for each town: 0, 2 and 5.

Think of the labels as heights. No road climbs more than it costs: 2 for 2, 3 for 3, and 5 for 7. To get from A to C you must climb 5 in all, however you wind. So every trip costs at least 5, and the route shows one that costs exactly 5. Add up the route, compare three roads, and every cheaper trip is ruled out, including those that nobody thought of.

A Loom program checks such evidence; it doesn't search for it. Three runs on this map:

| What it got | How it ended | What you know |
|---|---|---|
| labels 0, 2, 5 | accepted, for 6,966 work | the cheapest trip costs 5 |
| labels 0, 3, 5 | rejected, for 4,300 work: A to B climbs 3 and costs 2 | this evidence is bad; the claim may still be true |
| labels 0, 2, 5, but only 1,000 work | ran out | nothing, not even about the evidence |

Only the first line says something about the roads. You don't need a new language to do better: in most languages a result with three named values will do. What a price list adds is that "ran out" happens at the same step every time, and that "this is enough" can be proved.

## A price you can check by hand

The simplest example program adds 2 to a number. Programs are written as JSON, a plain data format, because Loom has no syntax of its own. This is its core:

```json
"sum":   ["prim", "add", ["left", "right"]],
"left":  ["local", "main.x"],
"right": ["literal", "two"]
```

Loom's price for an addition depends on the lengths of the numbers in binary: so much for each digit passed over, and 4p for working space, where p grows very slowly. For this program the whole sum shrinks to one line. Let a be the number of binary digits of the input, and p the number of binary digits of 2a + 8. For every whole number from 2 upwards:

**work = 4 · (a + p + 2)**

Take 3. In binary that is 11, so a = 2. 2a + 8 is 12, in binary 1100, so p = 4. The work is 4 · (2 + 4 + 2) = 32. The construction is the length of the answer: 5 is 101, so 3.

With 32 work and 3 construction, the program returns 5. With 31 work it pays 3, for starting and for reading two numbers. The addition costs 29, only 28 is left, and it stops, without a 0 or a guess.

For 1,000,000, which has 20 binary digits, the work is 112. (The inputs 0 and 1 are shorter than the 2 that is added, so the line doesn't fit them. They cost 31 each.)

The price list was a choice. But once it is fixed, this is a theorem: for every whole number, if the allowance covers the price in both currencies, the run gives the right answer and pays exactly that price. If it falls short in either, there is no answer. Testing can't show that, because there is always a next number. The proof was checked by Lean, a program that checks mathematical proofs.

For the route checker a formula was proved too, as an upper limit. It uses the number of towns, roads and route steps, and the largest number in the claim and the evidence. For our three towns it gives 14,750 work and 900 construction, about twice what the accepted run paid. It holds for every map, and for wrong evidence as well as right, as long as each town has its label. So you can set the allowance before you know whether the evidence is any good.

## What is proved, and what is only tested

Proved, about the rules of the language, as they were written out in Lean:

- Every run ends.
- A larger allowance never changes an answer that a smaller one already reached.
- The two price formulas above.
- If the route checker accepts, no trip is cheaper.

Only tested:

- That the software follows the rules. This goes for the evaluator, the program that runs Loom programs, and for the compiler, which is unfinished.
- That the rules in Lean are the rules in the manual. The Lean version was compared with the evaluator on examples.

So nothing is proved about the software that you would run. No human wrote the code or the rules of this version, which is one more reason to keep the lists apart.

## A stranger builds from the manual

One test of the rules came from outside. A contributor called nnevess, working with an AI agent, wrote a second evaluator in another programming language. By their report the agent worked from the written pages and never read the source code of the first evaluator.

When you build from a manual, every vague sentence becomes a decision. If a name breaks two rules at once, is that one error or two? The manual has to say, or the builder has to choose.

nnevess wrote down twelve such questions. Eight were settled by a new sentence in the rules. Four were already answered, in sentences that had been missed or misread. A second round, about the log that each run writes, gave ten more. The pages answered six of them, and four stayed open until the next version of the rules.

Then the two evaluators were compared, on more than 70,000 test runs of nnevess's own, and gave the same answers. That shows that two programs agree, not that the manual is clear. If you maintain a file format or a rule book, this is worth copying. Give a stranger the document, not the code, and ask for every place where they had to choose.

## What went wrong

Loom was meant as a tool for finding new mathematics. The project looked for a mathematical job that needs Loom, and so far it has found none.

One trial took a Loom program that checks proofs of impossibility: these conditions can never all be true together. The same checker was written in Lean alone, without Loom. There, too, it was proved that a yes is right, and that the number of steps has a limit. It answered all six test questions. Loom gave the same answer on four. On the other two its log grew past the size that the test allowed, so there was no answer to compare. Loom offers one price list for all programs and a log of every step. This job needed neither.

Another trial rediscovered an old identity with common tools:

(x² + y²)(u² + v²) = (xu + yv)² + (xv − yu)²

A short Python script tried 41 candidates for the last bracket, and one survived. An algebra program found the same one without any search. Six lines of Lean proved it for all whole numbers. Loom wasn't missed.

There was a smaller mistake of the same kind. The project wrote its own judge, a program that checks finished Lean proofs a second time. Nobody had looked whether Lean had such a tool. It had: `comparator`, public for a year and a half and by now part of Lean, does much of the same work.

These trials are small. They don't show that no job for Loom exists. They came after the language, and they should have come before it.

## What to take from it

**Do the job first with what exists.** One real job, to the end. Write down what hurts.

**Build only against that list.** If nothing on it calls for a new language, that is a result, and a cheap one.

**Answer doubt with a trial.** If somebody doubts that a tool is needed, do the same job without it.

**Before you build a safeguard for a system, look for the system's own.** We skipped that with Lean.

And for any program that can give up: let it say so. "No", "this evidence is bad" and "I ran out" are three different answers. Give them three different names, and no caller has to guess.
