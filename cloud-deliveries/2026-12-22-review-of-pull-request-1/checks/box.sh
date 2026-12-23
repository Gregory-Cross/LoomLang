#!/bin/bash
# box.sh BOXDIR CMD... : no network, no clone, no credentials, uid 65534, 6 GB per process. BOXDIR appears as /box.
B=$(readlink -f "$1"); shift
exec env -i PATH=/opt/node22/bin:/usr/local/bin:/usr/bin:/bin HOME=/tmp LANG=C.UTF-8 PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers NODE_PATH=/opt/node22/lib/node_modules OCAMLLIB="${BOXLIB:-}" BOXB="$B" \
unshare --net --mount --pid --ipc --fork --mount-proc bash -c '
 set -e; mkdir -p /mnt/box; mount --make-rprivate /; mount --bind "$BOXB" /mnt/box
 mount -t tmpfs tmpfs /home; mount -t tmpfs tmpfs /root; mount -t tmpfs -o mode=1777 tmpfs /tmp; mount -t tmpfs tmpfs /run 
 mkdir -p /home/box; mount --bind /mnt/box /home/box; umount /mnt/box; cd /home/box; unset BOXB; ulimit -v ${BOXMEM:-unlimited} || true
 ip link set lo up 2>/dev/null || true
 exec setpriv --reuid 65534 --regid 65534 --clear-groups --no-new-privs --bounding-set=-all "$@"' box "$@"
