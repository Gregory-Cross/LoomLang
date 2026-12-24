Healthy Proth17 smoke (both observers) completed equal before
remaining runs. Preserve original runner-r1.py hash. Correct a
possible deadline oversight: if child closes both pipes but keeps
running, use nonblocking wait4 and loop until each owned child is
reaped or deadline killed, never blocking outside deadline. This
is transport harness correction, not source/C or prediction change.
