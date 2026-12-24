# What is proved of each program

PROPOSED. For the owner; it may go on the front page or not. *Proved* means: a computer has checked every step of a mathematical proof, for all inputs, not only for examples. The proofs are about the written rules of the language. They don't say that the software which runs the programs, or the computer, makes no mistake.

"A yes is right" means: whenever the program says yes, on whatever input, the claim is true. A no only means that the evidence handed in was not accepted.

| Program | What it does | What is proved | What isn't |
|---|---|---|---|
| 1 to 5 | five small first examples: an addition, the larger of two numbers, two sums, a choice between two cases | nothing in these folders | |
| 6 Double | checks that n is twice q | a yes is right, and so is a no; what a run costs | |
| 7 Difference | computes a − b and fails if b is larger | the result, when it fails, and what a run costs | |
| 8 Prime number | checks evidence that a number is prime | a yes is right; good evidence always gets a yes. For the version in edition 4 also: a simple formula tells beforehand how much is enough to pay for the check | that every prime has such evidence |
| 9 Shortest walk | checks that a way through a network is the cheapest, that there is no way, or that ways can be made as cheap as you like | each of the three answers is right, if the input has the described form | what happens with an input of another form |
| 10 Pell's equation | checks that x and y are the smallest numbers with x² = d·y² + 1 | a yes is right; the right evidence gets a yes | the sister question with − 1 in place of + 1 |
| 11 Graph without crossings | checks evidence that a network can be drawn on paper without crossing lines | the lists in the evidence fit together and pass Euler's count, points − lines + areas = 2 | **that the drawing exists.** This follows by a well-known theorem that has not been checked by computer here |
| 12 Polynomial | checks evidence that a polynomial can't be split into factors | a yes is right, also when fractions are allowed in the factors | that every such polynomial has evidence which the program takes; some have none |
| 13 Code | checks how many places any two different words of a code differ in at least | a yes is right: no two words are closer, and two are exactly so close | that good evidence always gets a yes |
| 14 Table | stores numbers in a table and reads them again | a read gives the last number stored; what a run costs; the same for anyone who copies the two parts that store and read | the step that turns a position into a path through the table |
| 15 Divisible by three | reads a number written in 0 and 1 | nothing in these folders | |

Three programs also exist in a version for edition 4, the next edition of the language: 8, 10 and 13. For them the same is proved, and also that both versions say yes to the same inputs.
