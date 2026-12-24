#!/bin/sh
# images.sh TREE OUT: both images of every commit of a scratch tree since its base, OUT/N-r and OUT/N-p
T=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"; n=0
for c in $(git -C "$1" rev-list --reverse $3..HEAD); do n=$((n+1)); rm -rf "$2/$n-t" "$2/$n-r" "$2/$n-p"; mkdir "$2/$n-t"
  git -C "$1" archive $c | tar x -C "$2/$n-t"; (python3 -B $T/build.py "$2/$n-t" "$2/$n-r" regular; cat "$2/$n-r/warnings.txt") & python3 -B $T/build.py "$2/$n-t" "$2/$n-p" probe & wait; done
