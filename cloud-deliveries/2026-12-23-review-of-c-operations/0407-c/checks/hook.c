/* Counters for the step count; unused in the plain builds. */
#include <stddef.h>
#include <string.h>
unsigned long long steps; unsigned long long seen[2]; const void *who[2]; 
void see(const void *x,size_t i);
void see(const void *x,size_t i) { for (int k=0;k<2;++k) if (x==who[k] && i<64) seen[k]|=1ull<<i; }
/* a1_nat.c asks for it; no function here calls it. */
void a1_bit(void *c,unsigned p,size_t i,unsigned v);
void a1_bit(void *c,unsigned p,size_t i,unsigned v) { (void)c; (void)p; (void)i; (void)v; }
