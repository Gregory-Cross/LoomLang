/* Ordinary natural APIs only. No runtime frames, no direct limb access. */
#include "m1_nat.h"
#include "a1_nat.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int print_nat(const m1_nat *x) {
    char *s = NULL;
    if (m1_nat_decimal(x, &s) != NAT_OK) return 1;
    puts(s); free(s); return 0;
}
int main(int argc, char **argv) {
    if (argc < 3 || argc > 4) return 2;
    const char *op=argv[1];
    if (!strcmp(op,"quote-add") || !strcmp(op,"quote-sub")) {
        if (argc!=4) return 2;
        size_t a=(size_t)strtoul(argv[2],NULL,10), b=(size_t)strtoul(argv[3],NULL,10);
        if (!a || a>256 || !b || b>256) return 2;
        a1_quote q;
        if (!a1_price(!strcmp(op,"quote-add"),a,b,&q)) return 1;
        printf("%zu\n",q.w); return 0;
    }
    m1_nat a={0},b={0},z={0};
    int rc=0;
    if (m1_nat_parse(&a,argv[2]) != NAT_OK) return 1;
    if (argc==4 && m1_nat_parse(&b,argv[3])!=NAT_OK) { m1_nat_clear(&a);return 1; }
    if (!strcmp(op,"roundtrip") && argc==3) rc=print_nat(&a);
    else if (!strcmp(op,"copy") && argc==3) {
        if (m1_nat_copy(&z,&a)!=NAT_OK) rc=1; else rc=print_nat(&z);
    } else if (!strcmp(op,"pred") && argc==3) {
        m1_num s=m1_nat_predecessor(&z,&a);
        if (s==NAT_INVALID) puts("NO_PREDECESSOR");
        else if (s!=NAT_OK) rc=1;
        else rc=print_nat(&z);
    } else if (!strcmp(op,"width") && argc==3) {
        size_t w;
        if (m1_nat_width(&a,&w)!=NAT_OK) rc=1;else printf("%zu\n",w);
    } else if (!strcmp(op,"zero") && argc==3) printf("%d\n",m1_nat_zero(&a));
    else if (!strcmp(op,"equal") && argc==4) printf("%d\n",m1_nat_equal(&a,&b));
    else if (!strcmp(op,"compare") && argc==4) { int d=nat_compare(&a,&b);printf("%d\n",(d>0)-(d<0)); }
    else rc=2;
    m1_nat_clear(&z);m1_nat_clear(&b);m1_nat_clear(&a);return rc;
}
