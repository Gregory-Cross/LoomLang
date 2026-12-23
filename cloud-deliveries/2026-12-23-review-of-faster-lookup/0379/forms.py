"""The three forms, loaded from the author's notation.py (COMPACT, NESTED) and from the 0374 notation.py it is bound to (EXPLICIT)."""
import importlib.util, json, os, sys
S = os.environ["S"]; HERE = os.path.dirname(os.path.abspath(__file__))
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
import glob
N = load("n379", glob.glob(S + "/b/0379/dot-deliveries/*DOT-0379-*/notation.py")[0])
O = load("n374", S + "/w-0379/old/notation0374.py")
ref = load("ref", os.path.join(HERE, "..", "shared", "ref.py")); REF = S + "/ref-base/ref"
FORMS = {"COMPACT": (N.emit_compact, N.parse_compact), "NESTED": (N.emit_nested, N.parse_nested), "EXPLICIT": (O.inverse, lambda t: O.parse(t, graph_only=True)[0])}
def same(a, b):
    """Own comparison, field by field; sorts of values count (True is not 1); the order of object members does not."""
    if type(a) is not type(b): return False
    if type(a) is dict: return set(a) == set(b) and all(same(a[k], b[k]) for k in a)
    if type(a) is list: return len(a) == len(b) and all(map(same, a, b))
    return a == b
def there_and_back(form, g):
    """-> ("same"|"CHANGED"|"refused at writing"|"refused at reading", detail)"""
    e, p = FORMS[form]
    try: t = e(g)
    except Exception as x: return "refused at writing", type(x).__name__ + ": " + str(x)[:90], None
    try: h = p(t)
    except Exception as x: return "refused at reading", type(x).__name__ + ": " + str(x)[:90], None
    return ("same" if same(g, h) else "CHANGED"), t, h
