/* Only for the 32-bit build without a C library. */
#ifndef R_STDLIB
#define R_STDLIB
#include <stddef.h>
void *malloc(size_t); void *calloc(size_t,size_t); void free(void *);
#endif
