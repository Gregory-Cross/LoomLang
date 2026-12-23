#define LOOM_A1 1
#define LOOM_A2 1
#define LOOM_A3 1
#define A1_DEVELOPMENT 0
#include <stdio.h>
#include <stdbool.h>
#include <malloc.h>
#include <stdlib.h>
#include "m1_internal.h"
#include "a1.h"
#define S(t) printf(#t " %zu\n",sizeof(t))
int main(void){ S(block); S(cell); S(ticket); S(activation); S(m1_nat); S(argument_set); S(producer); S(open_subject);
 for(int i=0;i<5;i++) printf("block of %d slots: %zu asked, %zu chunk\n",i,sizeof(block)+8*i,malloc_usable_size(calloc(1,sizeof(block)+8*i))+8);
 for(int b=32;b<=1024;b*=2) printf("%d bits: %d asked, %zu chunk\n",b,b/8,malloc_usable_size(calloc(b/32,4))+8); }
