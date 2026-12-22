# Replay of finite desk checks
Run only the new packet scripts with Python 3 standard library. All paths
to public input blobs are relative to the scratch card folder. Each run
used the shared check lock and a 1 GiB virtual-memory limit, serially.
The commands from the packet directory were equivalent to:

    flock <dedicated-check-lock> bash -c 'ulimit -v 1048576; python -B prepare_census.py'
    flock <dedicated-check-lock> bash -c 'ulimit -v 1048576; python -B census_cases.py'
    flock <dedicated-check-lock> bash -c 'ulimit -v 1048576; python -B observer_crosscheck.py'
    flock <dedicated-check-lock> bash -c 'ulimit -v 1048576; python -B census_index.py'

These write only the desk packet's regenerated evidence. Scripts do not
read external secrets or private inputs or import the project. A replay
of the desk model is not an independent replay of the reference image.
Run in a scratch copy, not on the reviewed report. Acquisition hashes
are in INPUT_BINDINGS.json. No compiler, native code, reader binaries or
existing project scripts were run. No library downloads or web browsing.
