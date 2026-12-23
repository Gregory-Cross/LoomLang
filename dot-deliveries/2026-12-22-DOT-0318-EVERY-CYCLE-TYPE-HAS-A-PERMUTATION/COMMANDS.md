Run serially in a disposable copy of this directory, under 1GiB virtual memory. No external compiler, evaluator or solver:
    sha256sum -c FREEZE.sha256
    sha256sum -c SIMPLIFY-FREEZE.sha256
    sha256sum -c VERIFY-FREEZE.sha256
    ulimit -v 1048576
    python -B proof.py > RUN.log
    python -B simplify.py > SIMPLIFY.log
    python -B verify.py > VERIFY.log
Each run writes its own finite proof artifacts and logs. In the actual author runs a shared serial lock was held, released between each invocation. To audit only the already given finite certificate, use verify.py without search or trimming. The producer's time cap is 120s (400 sets per box); simplifier's 90s; exceeding a bound is not a pass. Original review core/support.py was not supplied and not run.
