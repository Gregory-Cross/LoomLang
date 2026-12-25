# A programming language with a price list, and no job for it

Ask a program whether there is a cheaper route. It searches, a time limit strikes, and the function returns `false`. Whoever called it reads: no, there is none. But nobody found that out. The program ran out of time, and somewhere on the way "I stopped looking" became "no".

Loom is a small, unfinished language built around that difference. This is what it does, what is known about it, and what went wrong. You will probably never use it. Some of this may be useful anyway.

## Three ways to end

A Loom program starts with an allowance. Each operation has a price from a fixed list: reading a value, calling a function, adding two numbers. A few steps, such as choosing a branch, are free. Before each operation the run compares the price with what is left. If it can't pay, it stops there and says so.

There are two currencies. *Work* pays for effort. *Construction* pays for what is newly built, such as the digits of a sum. Neither is seconds or bytes. The price of a run is the same on every computer.

Only calls can keep a program going for ever, and every call costs at least 1 work. So every run ends.

The idea of paying per step isn't new. Ethereum charges "gas" for each instruction, and running out is a defined outcome there too. What Loom tried to add is proof: to know the price before the run, for every input.

Here is a small example. Three towns, three one-way roads: A to B costs 2, B to C costs 3, A to C directly costs 7. Somebody claims that the cheapest way from A to C costs 5, and hands over evidence: the route A, B, C, and a label for each town, 0, 2 and 5.

Why labels? Look at each road. The label never rises by more than the road costs: 2 on a road that costs 2, 3 on one that costs 3, 5 on one that costs 7. So on any trip from A to C, however winding, the costs add up to at least the total rise, which is 5. Three small comparisons rule out every cheaper trip, including those that nobody thought of.

A Loom program checks such evidence. We ran it three times on this map:

| What we gave it | How it ended | What you know |
|---|---|---|
| labels 0, 2, 5 | accepted, for 6,966 work | no trip is cheaper than 5 |
| labels 0, 3, 5 | rejected, for 4,300 work | this evidence is bad; 5 may still be right, and here it is |
| labels 0, 2, 5, but only 1,000 work | ran out | nothing |

Only the first line says something about the roads. Many programs have one word, `false`, for the other two.

## A price you can check by hand

The simplest program on Loom's shelf of examples adds 2 to a number n. What does it cost?

Let a be the number of binary digits of n, and p the number of binary digits of 2a + 8. For every n from 2 upwards:

**work = 4 · (a + p + 2)**

Take n = 3. In binary that is 11, so a = 2. Then 2a + 8 = 12, in binary 1100, so p = 4. The work is 4 · (2 + 4 + 2) = 32. The construction is 3, one for each binary digit of the answer, 101.

With 32 work and 3 construction, the program returns 5. With 31 work it pays 3, for starting and for reading the two numbers. Then it stops before the addition, because that costs 29 and only 28 is left. It doesn't return 0 or a guess.

Take n = 1,000,000. That has 20 binary digits, so p = 6, and the work is 112. Numbers can grow a lot before the price does.

The formula follows from Loom's price for an addition, and somebody chose that price. Another list would give another formula. What isn't a matter of choice is the claim that comes after it: for every number, this allowance is enough, exactly this much is paid, and with less there is no answer. No amount of testing can show that, because there is always a next number. It was proved, and the proof was checked by Lean, a program that checks mathematical proofs line by line.

The route checker has such a formula too. It uses the number of towns, roads and route steps, and the largest number on the map. For our three towns it gives 14,750 work, about twice what the accepted run needed. It is generous, but it holds for every map and for all evidence of the right shape, right or wrong. So you can set the allowance before you know whether the evidence is any good.

## What is proved, and what is only tested

Proved, by the written rules of the language: every run ends. A larger allowance never changes an answer that a smaller one already reached. The adding program costs what the formula says. If the route checker accepts, no trip is cheaper.

Not proved: that the software follows those rules. The program that runs Loom, the evaluator, has only been tested. So has the compiler, which is unfinished. And the proofs are about a second text of the rules, written in Lean. That it says the same as the pages has been compared on examples, not proved.

A proof about rules and a test of software are both worth having. They answer different questions, and it is easy to quote the first when somebody asks about the second.

AI agents did nearly all of the work, under one person's direction. No human wrote the code or the specification of this version. That is one more reason to keep the two lists apart.

## A stranger builds from the page

The best test of the rules came from outside. A contributor called nnevess, working with an AI agent, wrote a second evaluator in Rust. By their report they worked from the written pages, and the AI agent never read the source of the first one.

When you build from a page, every vague sentence becomes a decision. If a name breaks two rules at once, is that one error or two? If a step is reached again while its own inputs are still being computed, which visit counts as the first? The page has to say, or the builder has to choose.

nnevess wrote down twelve such questions. Eight led to a new sentence in the rules. Four were already answered, in sentences that were easy to miss. A second round, about the log that each run writes, gave ten more. The pages settled six of them, and four stayed open until the next version of the rules.

Then the two evaluators were compared, on more than 70,000 test runs of nnevess's own. They agreed on all of them. But agreement shows only that two programs do the same thing. It doesn't show that the page says so. The list of questions was about the page. If you maintain a file format, a protocol or a rule book, this is worth copying: give a stranger the document, not the code, and ask for every place where they had to choose.

## What went wrong

The aim was new mathematics. The project looked for a mathematical job that needs Loom, and so far it has found none.

One trial took a Loom program that checks proofs of impossibility: these conditions can never all be true together. The same checker was written in Lean alone, without Loom. It was proved right there as well, with its own limit on the number of steps. On six test questions it gave all six answers. Loom gave the same answer on four. On the other two its log outgrew the space set aside for it, so there was no answer to compare. Loom has one price list for all programs and a log of every step. For this job neither was needed.

Another trial rediscovered an old identity with common tools:

(x² + y²)(u² + v²) = (xu + yv)² + (xv − yu)²

A short Python script tried 41 candidates for the last bracket, and one survived. An algebra package found the same one without any search. Six lines of Lean proved it for all whole numbers. Loom had nothing to add.

There was also a smaller mistake of the same kind. The project wrote its own judge, a program that checks finished Lean proofs once more, independently of how they were made. Lean already shipped tools for that, among them one called `lake comparator`, in a release ten weeks older than the judge. Nobody had looked. A part of the judge is still useful, because it ties the proofs to Loom's own files. The rest is work that others maintain better.

These trials are small. They don't show that no such job exists. They do show the order in which things were done: first the language, then the question of what needs it.

## What to take from it

**Do the job first with what exists.** Do one real job, to the end, with ordinary tools. Write down what hurts.

**Build only against that list.** If nothing on it calls for a new language, that is a result, and a cheap one.

**Answer doubt with a trial.** "Do we need this?" can be argued about without end. The checker in Lean alone was something else: it either works or it doesn't.

**Look for the host's own tool before you build a guard.** If you work inside a system, its makers have probably met your problem. Read their latest release notes first.

And one from the beginning, for any program that can give up: let it say so. A search that found nothing, evidence that was bad and a budget that ran out are three different things. Give them three different names, and no caller has to guess.
