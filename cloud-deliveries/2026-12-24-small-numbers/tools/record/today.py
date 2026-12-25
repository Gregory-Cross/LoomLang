"""Run today's program with its record to a file descriptor. argv: exe folder, start; the record goes to stdout"""
import os, sys, subprocess, tempfile; S = os.environ["S"]; sys.path.insert(0, S + "/d/2026-12-24-bare-time/tools"); import run as R
r, w = os.pipe(); f = tempfile.TemporaryFile(); f.write(R.offer(sys.argv[2])); f.seek(0)
p = subprocess.Popen([S + "/exe/%s/program" % sys.argv[1]], stdin=f, stderr=subprocess.DEVNULL, env={"LOOM_M1_READY": str(w)}, pass_fds=(w,)); sys.exit(p.wait())
