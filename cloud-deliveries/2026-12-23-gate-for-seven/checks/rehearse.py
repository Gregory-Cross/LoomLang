"""Runs the ```sh blocks of INSTALL.md, one after another in one shell, in a fresh clone.   python3 -B rehearse.py INSTALL.md CLONE P"""
import re, subprocess, sys
text = open(sys.argv[1], encoding="utf-8").read()
blocks = re.findall(r"^```sh\n(.*?)^```$", text, re.M | re.S)
script = "set -e -o pipefail\ngit config user.name Claude; git config user.email noreply@anthropic.com\n"
for k, b in enumerate(blocks):
    script += f"echo '=== block {k}'\n{b}\n"
p = subprocess.run(["bash", "-c", script], cwd=sys.argv[2], env={**__import__("os").environ, "P": sys.argv[3], "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True)
print(p.stdout); print("stderr:", p.stderr[-1500:]); print("exit", p.returncode, "of", len(blocks), "blocks"); sys.exit(p.returncode)
