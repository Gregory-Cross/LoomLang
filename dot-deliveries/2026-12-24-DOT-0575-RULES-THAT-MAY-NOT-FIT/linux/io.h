#ifndef DOT_IO
#define DOT_IO
#include <stdint.h>
#include <stdio.h>
#define _O_BINARY 0
#define _fileno fileno
#define _get_osfhandle(x) ((intptr_t)(x))
static inline int _setmode(int fd,int mode){(void)fd;(void)mode;return 0;}
#endif
