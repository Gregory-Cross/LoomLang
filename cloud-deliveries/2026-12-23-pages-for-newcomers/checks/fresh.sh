#!/bin/bash
# usage: fresh.sh SCRATCH NAME ; a new empty Ubuntu whose GitHub is the patched copy
docker rm -f $2 >/dev/null 2>&1; docker run -d --name $2 --network host -e https_proxy=$HTTPS_PROXY -v $1/bare.git:/srv/loom.git:ro fresh sleep infinity >/dev/null
docker exec $2 bash -c 'printf "[url \"file:///srv/loom.git\"]\n insteadOf = https://github.com/Gregory-Cross/LoomLang\n[safe]\n directory = *\n" > ~/.gitconfig'
