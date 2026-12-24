"""runs.py with the address and the undefined-behaviour sanitizer in the whole image."""
import sys; import base
old = base.Bench.__init__
def new(self, *a, **k): old(self, *a, **k); self.flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all"]; self.last = ["-fsanitize=address,undefined"]
base.Bench.__init__ = new
import runpy; sys.argv.pop(0); runpy.run_path(str(base.HERE / sys.argv[0]), run_name="__main__")
