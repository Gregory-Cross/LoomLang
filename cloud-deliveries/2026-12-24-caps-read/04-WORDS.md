# The pages, tried with readers

Three language models that know nothing of Loom each got one page, no script and a new question.

| Page | Question | Reader | `run.py --cap` |
|---|---|---|---|
| 10 | d = 7, four rows | 14,831 and 1081 | the same |
| 23 | five conditions, two steps | 6733 and 510 | the same |
| 25 | x² − 2xy + 5y² | 24,854 and 2356 | the same |

Each also said rightly what the cap promises and what not. They stumbled over 17 places; I mended those that could lead to a wrong number: "M₁ times the last number plus one", "the greatest number of a variable", "the longest such list's length plus 2", "size", used with two meanings, and which exponents count. 
**The mended words went to three new readers**, each with one page and another question:

| Page | Question | Reader | `run.py --cap` |
|---|---|---|---|
| 10 | d = 14, four rows | 17,255 and 1285 | the same |
| 23 | five conditions, three steps | 11,912 and 1097 | the same |
| 25 | 2x² + 2xy + 5y², two squares | 26,665 and 2546 | the same |

All three said rightly again what is promised and what isn't. I then mended three phrases that could be read two ways without changing these numbers: "in a list" and "the longest list" on 23, "three times two numbers" on 25. Those last mends went to nobody else.

In `docs/start/ENDINGS.md` stood "Five programs of the shelf have one". That was too little: 16 has a proved price too, and 17 and 21 a proved allowance, which `run.py` doesn't work out. Now it says for how many programs `run.py` prints one.
