# Checks of the lead reviewer

Each takes the author's folder as its first argument; `tools/` must be on PYTHONPATH.

- `chk68.py FOLDER_0368 THIS_FOLDER`: the 83 inputs that a lost guard of 0368 lets through. All 83: 0 with the guard, 1 without it.
- `lead72.py FOLDER_0372`: builds the graph and certificate of the empty tic-tac-toe board anew. Draw accepted for 11,644,290 / 681,254, "first wins" and "second wins" refused.
- `lead76.py FOLDER_0376`: nine false claims that 0376 must refuse, and three controls it must accept.
- `planar71.py FOLDER_0371 COUNT`: 15,000 drawn rotation systems on ten graphs with K5, K3,3 and unconnected parts, some with a changed forest or a split face. No false claim shown; every honest planar embedding shown. With `--plant` the judge is turned round and every line reports faults.
- For 0384 see `0384/lead_check_30.py`.
- `lead67.py FOLDER_0367 THIS_FOLDER`: the ten shapes with groups and prices, the author's 240 wrong inputs and the 33 new ones, all refused.
