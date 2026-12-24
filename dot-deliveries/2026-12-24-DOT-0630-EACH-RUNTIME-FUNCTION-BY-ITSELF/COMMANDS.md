# Replay ordinary natural regression on Linux
Materialize q0630/inputs and verify SHA and length against INPUT_BINDINGS before use. Let D be delivery, R the exact input compiler/m2/runtime directory, T a new /tmp directory and LOCK the shared lock. Generate the frozen panel with python3 "$D/model.py", byte-compare to PANEL.json and its SHA. No source alteration.

R0 plain direct standalone linking is retained as BUILD-R0.log. R1 build:
    flock -w 180 "$LOCK" bash -c 'ulimit -v 4194304; exec timeout 60 gcc -std=c11 -O2 -Wall -Wextra -Werror -ffunction-sections -fdata-sections -Wl,--gc-sections -I "$1" "$2/nat-test.c" "$1/m1_nat.c" "$1/a1_nat.c" -o "$3/nat-test"' _ "$R" "$D" "$T"
Standard linker dead section elimination permits a standalone natural library harness without unrelated runtime callbacks; all exercised functions remain unchanged. Record GCC version and binary SHA.

    flock -w 180 "$LOCK" bash -c 'ulimit -v 4194304; exec timeout 60 python3 "$1/run.py" "$2/nat-test"' _ "$D" "$T"
Panel runner starts one child at a time, 5s individual timeout. The result aggregate contains public mathematical outputs/digest only. Do not use this harness with other state, other inputs or altered code as evidence of the 22 assumptions.

For proposed comments, copy exact headers to a separate scratch tree and apply patch --batch --fuzz=0 -p1; compare postimages. No change to the project allowed by this author card. No independent premise review was performed.
