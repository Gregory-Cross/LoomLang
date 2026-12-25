Existing official executable q0327/toolchain/lean-4.34.0-linux/bin/lean --version, version logged. No download/install.
After freeze: python -B q0722/delivery/generate.py (fixed deterministic mathematical source generation only).
sha256sum q0722/delivery/generate.py q0722/delivery/lean/*.lean > q0722/delivery/SOURCE-FREEZE.sha256
bash q0722/delivery/run-fixed.sh (shared flock, VAS4GiB, 60s, -j1; full command source including process resource capture)
All 30 offered starts exit1 pre-proof. No retries, host or limit probing, no concurrent runs. All kernel measurement results NOT RUN.
Literature: public normal mathematical documentation lookup in LITERATURE.md.
Manifest: Python SHA256 byte checks on root-staged paths; no staged code executed.
