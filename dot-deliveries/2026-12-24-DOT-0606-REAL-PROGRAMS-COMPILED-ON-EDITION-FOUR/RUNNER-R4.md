Original Proth200 paired attempt stopped responding beyond the 60s
child deadline. Its output file contains a successful build only;
no terminal metrics are retained and no run verdict is inferred.
Interrupted the exact own runner session (exit130), releasing its
lock; no other process interrupted. Root informed immediately.
The identified harness bug: Python Popen.kill internally polls;
a second kill can reap before wait4, leaving resource status absent.
R4 uses one os.kill(SIGKILL) for its own unreaped child only,
then nonblocking wait4. Separate benign close-pipes-and-sleep
control at 0.2s deadline must finish with timeout before retry.
Source, plan, emitted units, cap and predictions unchanged.
