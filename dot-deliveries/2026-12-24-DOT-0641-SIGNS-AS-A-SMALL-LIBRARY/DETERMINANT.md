# Determinant before / after the library

For natural inputs [a,b,c,d] the ordinary exact mathematical signed determinant is a*d−b*c. Truncating natural sub would give wrong sign when ad<bc. Before, user has to hand-write sign convention at each site (4 mathematical pseudocode lines):

    p = a*d
    q = b*c
    if p < q then signed.1(q-p)
    else signed.0(p-q)

After, with reusable library (3 mathematical pseudocode lines, final can be inlined):

    p = a*d
    q = b*c
    subtract(fromNat(p), fromNat(q))

The exact resolved before program has 1 definition, 28 sites. After has 11 definitions and 159 sites total, but its own main is 21 sites, 138 reused library sites. On [2,7,3,4], determinant −13, both return signed.1(13) in both ordinary and linked-exact; before paid238/17, after339/27 (101 work,10 construction absolute overhead). Ordinary record bytes62,817 vs147,530. Library reduces repetitive source sign decisions and seven client sites, **not** paid cost in this example; no claim native optimization. Complete examples and source bindings provided. Reader's further signed division of determinant independently selected two examples, both author-executed at exact results, see READER.md / PAGE.md.
