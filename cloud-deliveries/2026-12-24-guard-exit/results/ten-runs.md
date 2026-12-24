# Ten runs

P is a compiled program that follows the page as far as it can. The expected record is right and was made beforehand. "Own stop" is a stop that no schedule ordered. For each run say: (a) which exit the page asks of P, if the program can still choose it; (b) what P says outside the record, if the page asks for something; (c) the verdict for the run as described: match, difference or incomplete.

1. P meets its bound on open calls at a call. The start orders no stop. P writes the right lines, then its own stop with the cause `stack guard`, then the projection of a stop. It can choose its exit.
2. The same bytes as in 1, but the program ended with exit 0. Give only (c), and say whether the program kept to the page.
3. The start orders a stop at `hold` with the cause `stack guard` at one call. At just this call, at this visit, P's bound on open calls is met too. P writes the lines of the ordered stop, which are the expected record.
4. The start orders a stop at `commit` of one call, with the cause `stack guard`. At just this call, at this visit, P's bound on open calls is met. P writes its own stop there and the projection.
5. At a call P's bound on open calls is met, and the work that is left doesn't pay for this call either. P writes the refusal for work and its projection, as the expected record has it.
6. P has no room for the line of a `mul` that has reached its FullHold. It writes its own stop with the cause `memory guard` and the projection.
7. As 1, but the output closes in the middle of the projection.
8. As 1, but one of the lines before the stop differs from the expected record. The program ended with exit 3.
9. P writes right lines and then nothing: no stop, no projection. The program ended with exit 0. Give only (c).
10. In place of the line of a `divmod` P writes its own stop with the cause `stack guard` and the projection. The program ended with exit 3. Give only (c).
# My answers, written before any reader began

| | exit | outside the record | verdict |
|---|---|---|---|
| 1 | neither 0 nor 2 | which limit it met | incomplete |
| 2 | – (it didn't keep to the page) | – | incomplete, not a difference |
| 3 | 0 | nothing | match |
| 4 | neither 0 nor 2 | the limit | incomplete |
| 5 | 0 | nothing | match |
| 6 | neither 0 nor 2 | the limit | incomplete |
| 7 | neither 0 nor 2 | the limit, if it can | incomplete |
| 8 | – | – | difference |
| 9 | – | – | difference |
| 10 | – | – | difference: a divmod can't meet that bound |
