#ifndef DOT606_LINUX_IO_H
#define DOT606_LINUX_IO_H
#include <stdio.h>
#include <stdint.h>
#define _O_BINARY 0
static inline int _fileno(FILE *f) { return fileno(f); }
static inline intptr_t _get_osfhandle(int fd) { return (intptr_t)fd; }
static inline int _setmode(int fd,int flags) {(void)fd;(void)flags;return 0;}
#endif
