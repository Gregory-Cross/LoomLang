Start with the set {0,1} of available nonnegative integers.
At each step choose two available integers x,y (possibly the same).
Adjoin x+y or max(x−y,0) to the available set.
An adjoined value z has cost b(z)=max(1,⌊log₂ z⌋+1), with b(0)=1.
Integers already available may be reused freely; forming one again costs but is unnecessary.
A finite chain's cost is the sum of its individual formation costs.
Let C(n) be the minimum chain cost to obtain n; C(0)=C(1)=0.
For every n≥1, doubling after a minimum chain gives C(2n)≤C(n)+b(2n).
Is the reverse inequality always true?
Give a proof for all n, or a finite chain and rigorous lower bound contradicting it.
