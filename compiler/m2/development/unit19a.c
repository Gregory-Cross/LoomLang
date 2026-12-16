/* Development unit only. Exercise the exact private production primitive. */
#include "../runtime/live.c"

int main(void)
{
    uint64_t x = 0;
    inc(&x);
    if (x != 1 || c.fault != OK_COUNT) return 1;
    x = UINT64_MAX - 3;
    for (unsigned i = 1; i <= 3; ++i) {
        inc(&x);
        if (x != UINT64_MAX - (3 - i) || c.fault != OK_COUNT) return 2;
    }
    inc(&x);
    if (x != UINT64_MAX || strcmp(evidence[c.fault], "counter-overflow")) return 3;
    return 0;
}
