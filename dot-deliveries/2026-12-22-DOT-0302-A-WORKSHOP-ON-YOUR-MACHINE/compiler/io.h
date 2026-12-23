#ifndef DOT_POSIX_IO_H
#define DOT_POSIX_IO_H
#include <stdio.h>
#include <stdint.h>
#include <fcntl.h>
/* Linux streams are already byte streams. Retain descriptor validity checks. */
#define _fileno fileno
#define _O_BINARY 0
static inline int _setmode(int fd, int mode) {
    return mode == 0 && fcntl(fd, F_GETFD) >= 0 ? 0 : -1;
}
static inline intptr_t _get_osfhandle(int fd) { return (intptr_t)fd; }
#endif
