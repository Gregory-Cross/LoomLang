from harness import *
fcntl.flock(lock,fcntl.LOCK_EX)
try:build_ref()
finally:fcntl.flock(lock,fcntl.LOCK_UN)
