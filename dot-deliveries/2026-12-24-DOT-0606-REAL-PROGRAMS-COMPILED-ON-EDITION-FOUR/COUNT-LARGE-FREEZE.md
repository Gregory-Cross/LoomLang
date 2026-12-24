Additional isolated count timing at larger completed sizes:
proth100, binary512, P03 1001-digit, P08 65537, P10 d661,
P12 wide128, sieve10000 and sort15 only if normal pair completes.
Use same exact exe SHA, start SHA, ordinary byte count/hash, caps.
These complete pair cases provide sizes where record backpressure
can hide native speed. If a count-only attempt caps, report that
and retain paired comparison. No extrapolation for missing sizes.
