# Replay

Take the public input tree verified by the parent card and assign its path
to `INPUTS`. Extract the new y-2 example files from
`cloud-deliveries/2026-12-24-three-for-math/patches/y-2-inequalities.patch`
into an owned scratch working directory. Their program SHA-256 is
`a16061e3a011f91beb25c884921cace228b4f75328bc139ec979baaaae0beb2b`.
The hand proof and arithmetic scripts do not use the other author
program `find.py`. Keep all productions outside the bound input tree.
The following commands are relative to scratch with this delivery at
`delivery/`. Use your one-run slot or shared lock around each block.

```sh
ulimit -v 4194304; ulimit -t 60
p=examples/24-linear-inequalities/program.json
timeout 90s python3 -B delivery/measure24.py "$p" --vectors
timeout 90s python3 -B delivery/measure24.py "$p" \
  examples/24-linear-inequalities/input-{1,2,3}.json delivery/input-10x10.json
```

```sh
ulimit -v 4194304; ulimit -t 120
timeout 150s python3 -B "$INPUTS/reference/ocaml/linux-quickstart.py" "$PWD/e4build" build
timeout 90s python3 -B delivery/native_replay24.py "$INPUTS" \
  examples/24-linear-inequalities/program.json "$PWD/e4build/evaluator" \
  examples/24-linear-inequalities/input-{1,2,3}.json delivery/start-10x10-offer.json
```

```sh
ulimit -v 8388608; ulimit -t 90
lean --version  # 4.34.0 required
timeout 120s lean -j1 delivery/Bounds24.lean
```

The raw wire record is checked in the unchanged runner's limited
buffer, hashed and discarded. It is not installed, uploaded or treated
as an independent qualification.
