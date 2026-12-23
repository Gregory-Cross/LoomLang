SRC holds nat7.c and nat7.h (delivered, or after `patch -p1 < nat7.patch`), RUNTIME is compiler/m2/runtime, SCRATCH any empty folder outside the repository.

    python3 -B answers.py SRC RUNTIME SCRATCH 0/2     # and 1/2: the other four builds; PLANT=ge, carry, borrow, amount, qwidth (qwidth2 after the patch)
    python3 -B steps.py SRC RUNTIME SCRATCH           # PLANT=fullscan or readmore after the patch
    python3 -B refusals.py DELIVERED PATCHED RUNTIME SCRATCH
    gcc -std=c11 -O2 -I A4 -I PATCHED -I RUNTIME compare_a4.c A4/a4_nat.c PATCHED/nat7.c RUNTIME/a1_nat.c RUNTIME/m1_nat.c hook.c -o SCRATCH/cmp

`steps.py` on the delivered file ends with exit 1: it names shifts of 0 that take fewer steps and reads than listed. No step count is above a price.
