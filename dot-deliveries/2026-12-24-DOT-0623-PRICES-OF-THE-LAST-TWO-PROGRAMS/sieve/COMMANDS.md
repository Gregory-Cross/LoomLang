# Replay
Use the parent's source stage: all 905 file length/hash checks; eleven Way A, eight last-lines-four, twelve one-shelf patches (source scope as documented). Lean4.34.0 core. Use exact E4 core cache only where both source and object hash match bound 0620 CACHE-MATCH.tsv. Fresh independent source objects otherwise. Verify SOURCE-CHECK.tsv. Original Shelf4.Prim is absent from bound sources; this is a new author compatibility lane (not replacement of the original file).

In temporary Lean module root with LEAN_PATH=TEMP/olean:TEMP, copy CountCompat623.lean from packet. Copy exact staged Shelf4/Count/Program.lean to module path, changing the import line from Shelf4.Prim to CountCompat623 only. Compare to Program-original.lean.txt and confirm byte identity of remaining lines. Copy exact Lucas from staged E3-shelf/Shelf/Prime/Lucas.lean to Shelf/Prime/Lucas.lean, and Mask, Fields, Sieve, Proved from staged E4-shelf/Shelf4/Count to Shelf4/Count. Compile these modules in order (all via parent lean.sh or equivalent shared flock wait180s, ulimit-v8388608, timeout150s, Lean -j1 -s65536):
1. CountCompat623 to olean/CountCompat623.olean
2. Shelf4/Count/Program to olean/Shelf4/Count/Program.olean
3. SievePrice623 to olean/SievePrice623.olean (own source; R8 successful)
4. Shelf/Prime/Lucas, Shelf4/Count/Mask, Shelf4/Count/Fields, Shelf4/Count/Sieve, Shelf4/Count/Proved to matching olean paths.
5. SievePrimePrice623 to olean/SievePrimePrice623.olean.
6. graph-bind.py exact staged examples/19-primes-below/program.json SieveGraph623.lean; compile SieveGraph623 into matching olean. Check source data and example digest identical.
7. python3 -B price.py 7 31 127 511 2047 yields frozen forecast; price-only calculation at 100000 and 1000000 separately under 4GiB/30s shared lease. No private records or network inputs. The measurement packet has actual evaluator commands and result hashes.
