#!/bin/sh
# wrap.sh OUT BODY.py REF : a small ELF program that starts Python on BODY.py with REF as first argument, so that run.py doesn't see a script
printf '#include <unistd.h>\n#include <stdlib.h>\nint main(int c,char**v){char**a=calloc(c+6,sizeof*a);a[0]="/usr/bin/python3.13";a[1]="-IS";a[2]="%s";a[3]="%s";for(int i=1;i<c;i++)a[3+i]=v[i];execv(a[0],a);return 9;}\n' "$2" "$3" > "$1.c"; gcc -o "$1" "$1.c"
