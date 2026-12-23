"""rehearse.py INSTALL.md: prints the `sh` blocks of the page, one script, for: python3 rehearse.py INSTALL.md | bash -e (in a fresh clone)"""
import re,sys
print("\n".join('echo "== block %d"\n%s'%(i,b) for i,b in enumerate(re.findall(r"```sh\n(.*?)```",open(sys.argv[1],encoding="utf-8").read(),re.S))))
