After freeze, the first complete panel yielded three differences, all
E3 Unicode-adjacent quoted field formatting: the old writer encoded
all bytes of a mixed ASCII/non-ASCII field in octal, while public C
records of these three preserve allowed ASCII bytes individually.
Both strings decode to the same byte sequence; not a logical mismatch.
R2 adjusts only the formatting rule (as in those examples) and retains
the explicit all-octal profile convention. All other algorithmic and
plan rules unchanged; rerun complete panel. Keep R1 counts.
