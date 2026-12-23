# How deep may a compiled program go

1. A compiled program stops today when 64 calls are open at once. Nobody ever worked out the 64.
2. It is far too careful: 64 open calls use about 3 % of the memory that is set aside for them.
3. It costs something real: the certificate for a prime of 33 digits stops, and so does a sum over a list of 63 items.
4. My proposal: let the compiler work out the number for each program, from what one of its calls really needs.
5. The number then lies between about 1,200 and 3,400 in the examples I measured. Every program gets at least 261.
6. Both certificates, for 33 and for 50 digits, then end with exactly the evaluator's record. So does the one for 100 digits.
7. In 323 runs of the contributor's examples, 1,000 open calls would have been enough for every run whose need is known.
8. It costs no speed in programs that don't go deep, and a few megabytes of memory.
9. Two slow places had to be repaired too. Without that, 800 open calls took 11 seconds in place of 0.3.
10. Only editions 3 and 4 change. Editions 1 and 2 keep 64, because frozen answers of edition 1 stop there.
11. When the limit is reached, the run still ends cleanly: the right words, a whole record up to there, everything given back.
12. The price of the proposal: the limit now depends on the C compiler and the system. Two builds of one program may stop at different places.
13. If you would rather have one number for all, 261 is the largest that is safe without other changes. It is enough for 50 digits, not for 100.
14. What stays limited: a prime of 1,000 digits would need about 3,300 open calls, and its program gets about 1,200.
15. One more flag for the linker would give more. I tried it once: 9,350 open calls. That can wait until somebody needs it.
16. Records hold deep runs back too: the 33-digit certificate writes 39 megabytes, and our own launcher cuts at 8. That limit needs a decision next.
17. The coming limit on living memory fits well: with it, the evaluator will also stop runs that go too deep.
18. Not tested: your own Windows compiler. I used a similar one, and ran the Windows programs in a stand-in for Windows.
19. **Decision for you: a number for each program (my lean), or 261 for all?**
20. The patch and its tests are ready for a review.
