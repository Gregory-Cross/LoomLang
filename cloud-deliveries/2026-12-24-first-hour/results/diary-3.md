# Diary
Read in order: docs/start/YOUR-OWN.md; docs/start/RUN.md (for building the evaluator). No checker or script source opened.
Data in PROBLEM.md came first, then cheapest.py, then the page. Correction: PROBLEM.md says "22 roads"; as lines this is 22 roads = 30 edges.

Guessing:
- "You need the evaluator, on Linux; type everything in the folder LoomLang": the build must put it in ../loom-linux; I learnt that only from RUN.md.
- "Is the last line of my file there?": the reply says "leads from 4 to 8", numbers; I needed my own list to see Quarry, Lighthouse.
- "Every one is used": means each point has an edge? or each edge? Never explained. I took it as points.
- "For 16 of the 30 edges there is one that leads back": I expected 8, my both-way roads. It is twice that. Not said.
- "`null` for a point that can't be reached": is that checked? 999 also gave `shown`, so no.
- "`shown`: The claim is true": which claim? It turns out only the Claim line, not from_start.
- End that can't be reached: no word in the page on what to do.

Messages:
- `| shown` (true claim, first try): 18 is the cheapest.
- `truth.0(⟨⟩) ... not shown`: refused; truth.0 looks like "true" to me; only RUN.md says it means false. No reason is given.
- `Not converted: the path must begin with the start` (end Hermitage, empty path): no way to ask "unreachable" here.
- others: see results in the terminal, expectations in EXPECT.md.
