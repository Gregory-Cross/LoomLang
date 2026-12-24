# Independent formula-only review • 0663

I read only delivery/FORMULA11.md, SHA256 dd68fe93f7fa23c3e04ed51b2a4e0084825dea638bec73382fb28e01115acae2, and did arithmetic by hand. No AST, script, source, author observation or other proof file was read or run. Formula20's input is unbound: NOT RUN, no independent computation attempted.

## Own 17-point input

Take 17 vertices labelled 0 through 16 and the path with 16 edges (0,1),(1,2),…,(15,16). For the four-field tree, take n=17, G as the tuple of 16 endpoint pairs, mode=0 and an empty certificate tuple. The page does not specify which encoding is expected to give mathematically valid graph evidence; this is an explicit natural/tuple tree consistent with its stated broad shape, not a claim that the actual checker admits or accepts this particular certificate. The graph itself is a simple 17-vertex path, hence planar. All natural fields are ≤17 and the tuple lengths are 4, 16, 2 and 0, so M=max(10,17,16,4,2,0)=17. This also uses the outer n field rather than forgetting it.

Using ordinary positive integer binary width:

    4M+4 = 72
    B = bits(72) = 7
    4B+4 = 32
    c = bits(32) = 6
    M² = 289
    K = 1776×289 + 4098×17 + 1946
      = (532800−19536) + (40980+28686) + 1946
      = 513264+69666+1946 = 584876

Then work-factor 5B+4c+3 = 35+24+3 = 62 and construction-factor B+1 = 8.

    W = 584876×62 = 35092560+1169752 = 36262312
    C = 584876×8 = 4679008

Candidate sufficient pair for this explicit M: **(36,262,312 work, 4,679,008 construction)**. This is the page's proposed conservative upper allowance, not the actual paid total or a measured lower bound. Its size does not establish that a smaller grant fails.

## Scope and verdict

PASS for independent calculation and clarity of the candidate's stated limits; NOT a pass of the universal source bound. The page distinguishes the assumed pinned AST site-count recurrence from the inductive proof still needed about reached environments and loop bounds. Counting all mutually exclusive arms makes the count conservative, but cannot establish finite recursion or natural widths without the stated invariants. Applying the tariff inequality is arithmetically plausible: compare tariff 4B+4+4c=56 ≤62 in my case; every event must independently have values within the width envelope, and the count must bound the total actually reached events. The supplied page says wrong numeric evidence is included, not only true embeddings, which is essential. That scope still depends on actual parser/entry admitting the advertised nested natural/tuple shape, and on every wrong-kind path behaving as described. No claim about malformed/unadmitted documents, interruptions, arbitrary other programs, physical memory/time or exact prices follows.

The open universal theorem is that every such admitted ordinary unmarked start with any adequate grant terminates with a value under the exact source and accounting semantics; this candidate page does not establish it. I cannot independently verify the 36 ASTs, 17 self loops, coefficient K, or the price table from the formula-only view. Formula20 and all source/native/installed runs: NOT RUN. Graph/path examples alone would not prove the width/loop invariants.
