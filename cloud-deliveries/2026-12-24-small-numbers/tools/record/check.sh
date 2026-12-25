#!/bin/bash
# check.sh SCRATCH START RECORD [PLANT]: compiles, runs, compares with the evaluator's record byte by byte
. $1/env; cd $S/rec; c=$(python3 rec.py $2 t_$$ "$4") || { echo "NOT MADE $2"; exit 2; }; $c > t_$$/r 2> t_$$/e; if cmp t_$$/r $3 > t_$$/c 2>&1; then echo "SAME $(stat -c %s $3) bytes $2"; else echo "DIFFERENT $2: $(cat t_$$/c t_$$/e | head -3)"; fi; [ -n "$KEEP" ] || rm -rf t_$$
