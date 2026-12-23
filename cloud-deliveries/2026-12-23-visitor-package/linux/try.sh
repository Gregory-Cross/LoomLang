# $1 system folder, $2 repository to clone from. Types the commands of docs/start/RUN.md on a system that has nothing.
set -e; r=$1; mount -t proc proc $r/proc 2>/dev/null || true; mkdir -p $r/repo; mount --bind $2 $r/repo
echo "http(s)_proxy=${HTTPS_PROXY:+set}"; [ -n "$http_proxy$HTTP_PROXY" ] && echo "Acquire::http::Proxy \"${http_proxy:-$HTTP_PROXY}\";" > $r/etc/apt/apt.conf.d/9proxy || true
cp /etc/resolv.conf $r/etc/resolv.conf; printf '#!/bin/sh\nexec "$@"\n' > $r/usr/bin/sudo; chmod +x $r/usr/bin/sudo
chroot $r env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root DEBIAN_FRONTEND=noninteractive sh -ec '
for c in git python3 gcc ocamlopt; do command -v $c || echo "$c: not there"; done
sudo apt-get update >/dev/null 2>&1; s=$(date +%s); sudo apt-get install -y git python3 gcc '"${3:-ocaml}"' > /tmp/apt.log 2>&1; echo "install: $(($(date +%s)-s)) s, $(grep -c "^Setting up" /tmp/apt.log) packages, $(grep -E "disk space|to unpack" /tmp/apt.log)"
python3 --version; ocamlopt -version; gcc --version | head -1
git config --global safe.directory "*"; git config --global url./repo.insteadOf https://github.com/Gregory-Cross/LoomLang
rm -rf /root/new; mkdir /root/new; cd /root/new
git clone -q https://github.com/Gregory-Cross/LoomLang
cd LoomLang
python3 reference/ocaml/linux-quickstart.py ../loom-linux build
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/first.json
python3 reference/ocaml/linux-quickstart.py ../loom-linux suites'
