"""The author's ten programs (lang.py of the delivery, folder as argument) in this counter, both rules of Q2."""
import sys; sys.dont_write_bytecode = True; sys.path.append(sys.argv[1]); import lang; from count import count
for last in (False, True): print([count(lang.doc(*lang.TEN[k], {'W': 10**6, 'C': 10**6, 'L': 10**6}), last=last).largest for k in lang.TEN])
