# Colour the numbers — a certificate you can check yourself

Try three colours on 1–13. The rule is simple: if two numbers of one colour add to a number of the same colour, the certificate fails, even if the two numbers are equal.

Numbers:  1  2  3  4  5  6  7  8  9 10 11 12 13
Colours:  A  B  B  A  C  C  C  C  C  A  B  B  A

A={1,4,10,13}, B={2,3,11,12}, C={5,6,7,8,9}. The colours are the entire certificate: you don't have to trust how they were found. Check every pair of positive integers a≤b with a+b≤13, including a=b. This is 42 checks; reject if all three have the same letter. The E3 run on Linux by Dot returned color_result.0(⟨⟩), with exact paid work 2937, construction 144, and 872 paid events. It says a three-colour Schur colouring of 1..13 exists. It doesn't say a larger one is impossible: that needs the separate forced-choice proof. Our tree checker verifies the impossibility at14 in the executable model; the physical historical evaluator run reached its capture cap, so do not call that actual run a pass.

Or try four numbers and two colours: A B B A. 1+1=2 gives A,A,B; 1+2=3 gives A,B,B; 1+3=4 gives A,B,A; 2+2=4 gives B,B,A. All pass. Actual historical E3 output .0, paid W422,C25, 122 events. If you change 4 to B then 2+2=4 fails.

For equal steps, AA BB AA BB on 1..8 avoids monochromatic three-term progressions. The E3 checker paid W1004,C54, 292 events and returned .0. For 9 numbers, the full forced-choice tree is a different certificate: every possible next colour either forces an arithmetic progression or leads to another checked branch. The historical E3 run checked all 79 nodes, paid W97760,C7319, 18482 events, and returned truth.1(⟨⟩), establishing W(2,3)=9 together with the eight-number certificate.

These are long-known mathematical results. Loom's demonstration is the difference between finding, checking a supplied witness, and proving no witness can exist.

Separate follow-up: the entire impossible-14 proof was then checked using 65 small historical E3 runs. A separate finite coverage check proves every possible colouring extending the first colour normalization reaches one of the 167 checked frontier prefixes. Together the runs prove S(3)=13. The original full physical run remains incomplete; this is a compositional proof, not a claim it finished.
