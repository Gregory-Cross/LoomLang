"""PROPOSED, in a scratch copy only: m1_nat_parse and m1_nat_decimal take nine digits in one pass over the limbs, not one.

The work stays quadratic and falls by about nine. This script checks the changed functions with nat_check.py and times them."""
import resource, sys, time
import build
import lab
import nat_check
import reader_times as T

EDITS = [("m1_nat.c", """    for (size_t i = 0; i < length; ++i) {
        uint64_t carry = (unsigned)(decimal[i] - '0');
        for (size_t j = 0; j < n.count; ++j) {
            uint64_t v = (uint64_t)n.limbs[j] * 10 + carry;
""", """    /* Nine digits at a time: 10^9 < 2^32, so limb * scale + carry stays below 2^64. */
    for (size_t i = 0; i < length;) {
        uint64_t carry = 0, scale = 1;
        for (size_t end = i + (length - i - 1) % 9 + 1; i < end; ++i, scale *= 10) carry = carry * 10 + (unsigned)(decimal[i] - '0');
        for (size_t j = 0; j < n.count; ++j) {
            uint64_t v = (uint64_t)n.limbs[j] * scale + carry;
"""), ("m1_nat.c", """            tmp.limbs[i] = (uint32_t)(v / 10);
            rem = v % 10;
        }
        s[length++] = (char)('0' + rem);
        trim(&tmp);
""", """            tmp.limbs[i] = (uint32_t)(v / 1000000000);
            rem = v % 1000000000;
        }
        trim(&tmp);
        /* The highest group has no leading zeros, any other has nine digits. */
        bool last = m1_nat_zero(&tmp);
        for (size_t k = 0; k < 9 && (!last || rem || !k); ++k, rem /= 10) s[length++] = (char)('0' + rem % 10);
""")]


def main():
    for c in ("gcc-asan", "clang-asan"):
        bad, kinds, wall = nat_check.check(build.nat(c, EDITS), 20, 3)
        print(c, "operations", sum(kinds.values()), "first difference:", bad, flush=True)
        if bad:
            sys.exit(1)
    for name in ("E1 one decimal numeral", "E3 one binary numeral, offered, so it is printed"):
        edition, make = T.KINDS[name]
        raw = T.template(edition)
        data = make(lab.offer_of(raw, "ordinary", True), 125000 if edition == 1 else 500000)
        outs = []
        for edits in ((), EDITS):
            for c in ("gcc-plain", "gcc-O2"):
                image, _ = lab.build(raw, c, edits=edits)
                a = resource.getrusage(resource.RUSAGE_CHILDREN); got = lab.run(image, data, timeout=100); b = resource.getrusage(resource.RUSAGE_CHILDREN)
                outs.append(got[1])
                print(f"{name}, {len(data)} bytes, {c}, {'proposed' if edits else 'as it is'}: exit {got[0]}, {b.ru_utime - a.ru_utime:.2f} s", flush=True)
        assert outs.count(outs[0]) == len(outs)


if __name__ == "__main__":
    main()
