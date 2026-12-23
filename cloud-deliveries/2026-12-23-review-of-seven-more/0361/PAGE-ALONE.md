2026-12-23T10:44:45Z
# Notes on using the page alone (written before opening REPORT, TERMS, PRICE, or any script but extract.py)
Program: a/own.py. Input (a,b,c,raw fraction f); returns mean (a+b+c)/3 reduced, div(a+b+c,3), mean - quotient, its order against f, order of the sum against 3. Uses add, div, fromnat, cmp, frac_read, frac_fromint, frac_sub, frac_cmp. Four inputs on the evaluator, all as computed by hand (including a sum near 10^40 and a zero denominator, which came back as my own <2>). It worked at the first run.
Points where the page alone did not say what I needed:
1. No signature list: whether frac_read takes one pair or two arguments, and how many arguments each operation takes, had to be read from "parameters" in the extracted JSON.
2. No result kinds: that cmp returns a bare order.0/1/2 and frac_cmp returns qout.0(order.j); that frac_fromint wraps its answer in qout; what frac_harmeach returns as against frac_harmfinal. I had to guess and run.
3. Refusal of the integers is option.0(empty), of the fractions qout.2(empty): a user who chains integer results into the next call has to unwrap one but not the other. The page says both but in different paragraphs.
4. The page sets no rule for the grant: how much W and C to give. It names no formula or file. I gave 10^12 each.
5. The instruction "Copy its definitions/pool/declarations into your graph" does not warn that pool labels and definition names of the copied part may collide with mine, nor that two labels may not hold one value (so a user's own `n1:1` beside the copied `one:1` is refused).
6. extract.py's first name is the entry and becomes program.entry; it must be overwritten by hand with main; said on the page.
7. The page's "zrow.1(0) is -1" is clear; "declared choices" (zrow, qout) were in the extracted part, so no trouble.
