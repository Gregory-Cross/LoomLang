# Commands and scope
The public pin and every named prior public input were retrieved with depth-one Git fetch at exact commit, git cat-file blob and SHA-256; only named files were extracted. The separately supplied technical reviewer files were digested at source by Get-FileHash -Algorithm SHA256 and again after byte-preserving transfer. No private routing record included.
Recovery clock: see RECOVERY-START.txt. No work was executed before the accepted receipt; earlier scratch was lost and restored from the same verified inputs. Freeze and model bytes in BEFORE-RUN.sha256 predate the successful check.
In delivery: sha256sum FREEZE.md desk.py > BEFORE-RUN.sha256; python -B --version; flock <shared scratch check lock> bash -c 'ulimit -v 1048576; python -B desk.py'; sha256sum -c BEFORE-RUN.sha256.
CHECK.log records the executable's actual tool version, start/end UTC, counts and exit. Lean NOT RUN; no compiler invocation, no install, no author scripts executed.
