"""The time of one image at its full limit.   python3 full.py NAME   with TREE"""
import sys, time
import made, rig
name = sys.argv[1]
u, m = rig.whole(rig.raw(made.start(made.FAMILIES[name], 6)[0])); D = m["stack"]["D"]; exe = rig.link(u)
t = time.time(); code, out, err, live = rig.run(exe, rig.raw(made.start(made.FAMILIES[name], D - 2)[0]), timeout=300)
print("%-8s %-9s D %d: %.1f s, exit %d, %d bytes" % (rig.TREE.name, name, D, time.time() - t, code, len(out)))
