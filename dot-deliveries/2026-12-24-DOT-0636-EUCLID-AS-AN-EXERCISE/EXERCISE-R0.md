## Exercise · Greatest common divisor

A run for (1071,462) returns 21. But it doesn't test every possible divisor.

Here is the computation on natural numbers a,b. A subtraction happens only on the larger number.

    gcd(a,b):
      if a=b, return a
      if a<b:
        if a=0, return b
        else return gcd(a,b-a)
      else:
        if b=0, return a
        else return gcd(a-b,b)

The greatest common divisor g is a common divisor which every common divisor divides. This definition includes g=0 for a=b=0: every natural divides 0, and only 0 satisfies that condition. On other inputs it agrees with the largest common divisor.

**Your task:** trace one run, prove that it ends and gives this divisor for every a,b, and think how much allowance it needs. A stopped run is not an answer.

<details><summary>Hint 1</summary>

Try (15,6). Write the successive pairs until one of the return lines applies. What decreases on each recursive call? On screen: your list of pairs and a natural number that strictly decreases.

</details>
<details><summary>Hint 2</summary>

If d divides a and b, what about a-b when a>=b? Try the converse using a=(a-b)+b; repeat with the other order. On screen: one sentence connecting the common divisors before and after a recursive step, in both directions.

</details>
<details><summary>Hint 3</summary>

In each return line, describe all the common divisors. Use induction on a+b (the next sum is smaller), not induction on a alone. How many calls can that sum afford? On screen: the three return cases, the two induction cases, and a bound on the number of calls. You need not know the numerical prices yet.

</details>
