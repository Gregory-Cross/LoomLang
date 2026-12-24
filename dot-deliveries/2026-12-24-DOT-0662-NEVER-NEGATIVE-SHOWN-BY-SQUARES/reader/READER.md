# Independent page-only reader • 0662

Read PAGE.md only, SHA256 dc600b2a92fda131566574961fd2a4a09a35ba45cd3a33041f05aef251c7b815 (matched the supplied frozen hash). No implementation, author result, prior proof or runtime consulted. Own identity forecast previously frozen in READER-FREEZE.md.

## Hand proof

Let p=x²+y²+z²−xy−yz−zx. Expansion gives

    2p = (x−y)²+(y−z)²+(z−x)².

Each square is nonnegative at every rational assignment; dividing by positive 2 preserves nonnegativity. Equality holds exactly when x=y=z (all three squares vanish). The page's common denominator D=2 allows positive integer weights 1,1,1, even though actual weights in p are rational halves.

## My encoded evidence

Fixed variable order [x,y,z], numerator P=2p, D=2. The input written from the page alone is:

    [3,2,
      [
        [[0,0,2],[2,0]],
        [[0,1,1],[0,2]],
        [[0,2,0],[2,0]],
        [[1,0,1],[0,2]],
        [[1,1,0],[0,2]],
        [[2,0,0],[2,0]]
      ],
      [
        [1,[
          [[0,1,0],[0,1]],
          [[1,0,0],[1,0]]
        ]],
        [1,[
          [[0,0,1],[0,1]],
          [[0,1,0],[1,0]]
        ]],
        [1,[
          [[0,0,1],[1,0]],
          [[1,0,0],[0,1]]
        ]]
      ],
      [[0,0,2],[0,1,1],[0,2,0],[1,0,1],[1,1,0],[2,0,0]]
    ]

All polynomial rows are strictly increasing lexicographically and have one positive member in the coefficient pair; weights and denominator are positive. K is sorted and distinct and includes exactly the pairwise exponent sums. Hand coefficient check, in K order:

    z²: 0+1+1 = 2
    yz: 0−2+0 = −2
    y²: 1+1+0 = 2
    xz: 0+0−2 = −2
    xy: −2+0+0 = −2
    x²: 1+0+1 = 2

Each cross coefficient has two ordered products, each −1. The checker should accept this evidence *if the actual source and its theorem match the page*. Changing the xy numerator pair [0,2] to [0,1] fails coefficient equality. Removing [1,1,0] from K fails coverage, even if the remaining comparisons agree. Replacing one square by its negative polynomial preserves its square and is not a valid wrong-identity control.

## Verdict

PASS as a hand-checkable mathematical page. I could write a complete typed input on the first pass without code. The denominator-clearing example grants rational coefficients without requiring reduction. The cancellation example on the page is useful: K has mixed terms even when absent from P, so omission cannot silently stand for equality. I would clarify that the supplied inequality certificate is for p = P/D (not P itself), and it is a certificate of nonnegativity over rational inputs, not a complete method for deciding that property. The page already distinguishes rejected evidence and an unfinished run from mathematical falsehood, and explicitly conditions a positive program answer on an exact source theorem.

Numerical grant, host speed, exact returned tag and actual execution are not derivable from the page. No native/model run or proof replay was performed.
