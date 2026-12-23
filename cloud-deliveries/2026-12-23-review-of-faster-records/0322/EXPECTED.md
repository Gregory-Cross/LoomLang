# Expectations, frozen before measuring

Subject: the change b7d035d (new) against its parent (old), `compiler/m2/machine` and `runtime`, and the delivery on `origin/dot/0322-stack-room-of-many-branches`.
All below is INFERENCE from reading the source; nothing was compiled when this was written.

1. gcc 13 and 14 with the recipe's flags give the author's numbers: flat-1000 256 (old 72,208), calls-1000 336 (old 136,256), and the thresholds of the REPORT table
   (old flat 52/53, subject 52/53, unequal m140 pass, calls 27/28; new subject 79/80, unequal 157/158, flat and calls no limit).
2. Other compilers move the bytes by some tens and so move a threshold by at most two or three steps. Windows ABI: a little more (shadow space of 32 bytes, saved
   registers): new flat about 272-304, as the change's own message says 272. The order "new constant, old linear" holds for all.
3. With -O2 or -O1 the old layout need not be linear, as the clearing of cells can be merged; new stays constant.
4. The `.su` number equals 8 + pushes + constant sub for each generated function at -O0, unless a call passes arguments on the stack. A helper with more than six (four on
   Windows) arguments would make gcc push beyond the `.su` number. I expect none of the generated calls to have so many.
5. clang's `.su` leaves out the return address and maybe the pushes, so it may lie below the machine code's number. That would be the one kind of case where "the number" is too low.
6. B is the greatest sum over a chain of at most 64 frames, so the depth reached by generated code at run time is at most B, and equal to B when the longest chain runs.
7. The helpers below the last frame use some kilobytes, far less than 1 MiB.
8. A frame understated by 16 bytes, and a function left out, are each noticed.
9. Admitted new programs built with gcc-14 and clang print byte for byte what the reference evaluator prints.

Pass: 1, 6-9 hold for gcc; any case with real use above the estimate is written down with its size.
