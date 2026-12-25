"""Every n-th fault of a shelf's check.py. shard.py SHELF I N (run in the shelf's folder)"""
import sys; sys.dont_write_bytecode = True
i, n = map(int, sys.argv[1:3]); sys.argv = ["check.py"]; sys.path.insert(0, "checks")
import check
check.FAULTS = check.FAULTS[i::n]; print(len(check.FAULTS), "faults"); sys.exit(check.faults())
