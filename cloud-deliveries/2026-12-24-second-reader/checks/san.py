"""san.py FIRST LAST: run.py with the address, undefined and leak checks of GCC."""
import os, sys
sys.path[:0] = [os.environ["LOOM_SHIM"], os.path.dirname(os.path.abspath(__file__))]
import both; both.FLAGS[1] = "-O1"; both.FLAGS += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-g"]
import run; run.main()
