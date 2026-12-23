From delivery directory, 1GiB address limit and existing shared native lock:
ulimit -v 1048576
flock ../../loom-workshop-r5/build.lock gcc -std=c11 -Wall -Wextra -Werror -pedantic -O0 -shared -fPIC nat7.c m1_nat.c -o ../nat7-R2-O0.so
flock ../../loom-workshop-r5/build.lock gcc -std=c11 -Wall -Wextra -Werror -pedantic -O2 -shared -fPIC nat7.c m1_nat.c -o ../nat7-R2-O2.so
flock ../../loom-workshop-r5/build.lock timeout 180s python -B check.py ../nat7-R2-O0.so
flock ../../loom-workshop-r5/build.lock timeout 180s python -B check.py ../nat7-R2-O2.so
timeout 30s python -B counts.py
R0 and R1 historical source copies and logs preserved. Initial freeze nat7.c refers nat7-r0.c; R1 freeze refers nat7-r1.c; R2 current nat7.c. No generated binaries in public delivery.
