# SOURCE — measured stack and guard disposition

All bytes from GCC -fstack-usage (static reports; x86-64 Linux only). Model cells and approximate bytes frozen; measured root and largest generated function shown separately. Accepted = source a1_bundle.finish with reported measured frames under 4000 and independent static check. Run columns count canonical exact reference matches / observer rows (not-run rows are not passes).

| Design | old modeled cells / bytes | old measured root / max | old finish | old exact / rows | new modeled cells / bytes | new measured root / max | new finish | new exact / rows |
|---|---:|---:|---|---:|---:|---:|---|---:|
| flat-2 | 9 / 368 | 352 / 352 | accept (B=352) | 6 / 6 | 5 / 272 | 256 / 256 | accept (B=256) | 6 / 6 |
| flat-10 | 33 / 944 | 928 / 928 | accept (B=928) | 9 / 9 | 5 / 272 | 256 / 256 | accept (B=256) | 9 / 9 |
| flat-50 | 153 / 3824 | 3808 / 3808 | accept (B=3808) | 9 / 9 | 5 / 272 | 256 / 256 | accept (B=256) | 9 / 9 |
| flat-52 | 159 / 3968 | 3952 / 3952 | accept (B=3952) | 9 / 9 | 5 / 272 | 256 / 256 | accept (B=256) | 9 / 9 |
| flat-53 | 162 / 4048 | 4016 / 4016 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 272 | 256 / 256 | accept (B=256) | 9 / 9 |
| flat-64 | 195 / 4832 | 4816 / 4816 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 272 | 256 / 256 | accept (B=256) | 9 / 9 |
| flat-100 | 303 / 7424 | 7408 / 7408 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 272 | 256 / 256 | accept (B=256) | 9 / 9 |
| flat-250 | 753 / 18224 | 18208 / 18208 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 272 | 256 / 256 | accept (B=256) | 9 / 9 |
| flat-1000 | 3003 / 72224 | 72208 / 72208 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 272 | 256 / 256 | accept (B=256) | 9 / 9 |
| nested-1 | 5 / 272 | 256 / 256 | accept (B=256) | 6 / 6 | 4 / 256 | 224 / 224 | accept (B=224) | 6 / 6 |
| nested-2 | 8 / 352 | 320 / 320 | accept (B=320) | 6 / 6 | 5 / 272 | 256 / 256 | accept (B=256) | 6 / 6 |
| nested-4 | 14 / 496 | 464 / 464 | accept (B=464) | 6 / 6 | 7 / 320 | 304 / 304 | accept (B=304) | 6 / 6 |
| nested-8 | 26 / 784 | 752 / 752 | accept (B=752) | 6 / 6 | 11 / 416 | 400 / 400 | accept (B=400) | 6 / 6 |
| nested-16 | 50 / 1360 | 1328 / 1328 | accept (B=1328) | 6 / 6 | 19 / 608 | 592 / 592 | accept (B=592) | 6 / 6 |
| nested-32 | 98 / 2512 | 2480 / 2480 | accept (B=2480) | 6 / 6 | 35 / 992 | 976 / 976 | accept (B=976) | 6 / 6 |
| nested-50 | 152 / 3808 | 3776 / 3776 | accept (B=3776) | 6 / 6 | 53 / 1424 | 1408 / 1408 | accept (B=1408) | 6 / 6 |
| nested-52 | 158 / 3952 | 3920 / 3920 | accept (B=3920) | 6 / 6 | 55 / 1472 | 1456 / 1456 | accept (B=1456) | 6 / 6 |
| nested-53 | 161 / 4016 | 4000 / 4000 | refuse: root frame reaches stack probe boundary | 0 / 6 | 56 / 1504 | 1472 / 1472 | accept (B=1472) | 6 / 6 |
| nested-64 | 194 / 4816 | 4784 / 4784 | refuse: root frame reaches stack probe boundary | 0 / 6 | 67 / 1760 | 1744 / 1744 | accept (B=1744) | 6 / 6 |
| nested-96 | 290 / 7120 | 7088 / 7088 | refuse: root frame reaches stack probe boundary | 0 / 6 | 99 / 2528 | 2512 / 2512 | accept (B=2512) | 6 / 6 |
| nested-128 | 386 / 9424 | 9392 / 9392 | refuse: root frame reaches stack probe boundary | 0 / 6 | 131 / 3296 | 3280 / 3280 | accept (B=3280) | 6 / 6 |
| nested-152 | 458 / 11152 | 11120 / 11120 | refuse: root frame reaches stack probe boundary | 0 / 6 | 155 / 3872 | 3856 / 3856 | accept (B=3856) | 6 / 6 |
| nested-156 | 470 / 11440 | 11408 / 11408 | refuse: root frame reaches stack probe boundary | 0 / 6 | 159 / 3968 | 3952 / 3952 | accept (B=3952) | 6 / 6 |
| nested-157 | 473 / 11504 | 11488 / 11488 | refuse: root frame reaches stack probe boundary | 0 / 6 | 160 / 4000 | 3968 / 3968 | accept (B=3968) | 6 / 6 |
| nested-158 | 476 / 11584 | 11552 / 11552 | refuse: root frame reaches stack probe boundary | 0 / 6 | 161 / 4016 | 4000 / 4000 | refuse: root frame reaches stack probe boundary | 0 / 6 |
| nested-160 | 482 / 11728 | 11696 / 11696 | refuse: root frame reaches stack probe boundary | 0 / 6 | 163 / 4064 | 4048 / 4048 | refuse: root frame reaches stack probe boundary | 0 / 6 |
| nested-200 | 602 / 14608 | 14576 / 14576 | refuse: root frame reaches stack probe boundary | 0 / 6 | 203 / 5024 | 5008 / 5008 | refuse: root frame reaches stack probe boundary | 0 / 6 |
| subject-1 | 5 / 272 | 256 / 256 | accept (B=256) | 6 / 6 | 4 / 256 | 224 / 224 | accept (B=224) | 6 / 6 |
| subject-2 | 8 / 352 | 320 / 320 | accept (B=320) | 6 / 6 | 6 / 304 | 272 / 272 | accept (B=272) | 6 / 6 |
| subject-4 | 14 / 496 | 464 / 464 | accept (B=464) | 6 / 6 | 10 / 400 | 368 / 368 | accept (B=368) | 6 / 6 |
| subject-8 | 26 / 784 | 752 / 752 | accept (B=752) | 6 / 6 | 18 / 592 | 560 / 560 | accept (B=560) | 6 / 6 |
| subject-16 | 50 / 1360 | 1328 / 1328 | accept (B=1328) | 6 / 6 | 34 / 976 | 944 / 944 | accept (B=944) | 6 / 6 |
| subject-32 | 98 / 2512 | 2480 / 2480 | accept (B=2480) | 6 / 6 | 66 / 1744 | 1712 / 1712 | accept (B=1712) | 6 / 6 |
| subject-50 | 152 / 3808 | 3776 / 3776 | accept (B=3776) | 6 / 6 | 102 / 2608 | 2576 / 2576 | accept (B=2576) | 6 / 6 |
| subject-52 | 158 / 3952 | 3920 / 3920 | accept (B=3920) | 6 / 6 | 106 / 2704 | 2672 / 2672 | accept (B=2672) | 6 / 6 |
| subject-53 | 161 / 4016 | 4000 / 4000 | refuse: root frame reaches stack probe boundary | 0 / 6 | 108 / 2752 | 2720 / 2720 | accept (B=2720) | 6 / 6 |
| subject-64 | 194 / 4816 | 4784 / 4784 | refuse: root frame reaches stack probe boundary | 0 / 6 | 130 / 3280 | 3248 / 3248 | accept (B=3248) | 6 / 6 |
| subject-76 | 230 / 5680 | 5648 / 5648 | refuse: root frame reaches stack probe boundary | 0 / 6 | 154 / 3856 | 3824 / 3824 | accept (B=3824) | 6 / 6 |
| subject-78 | 236 / 5824 | 5792 / 5792 | refuse: root frame reaches stack probe boundary | 0 / 6 | 158 / 3952 | 3920 / 3920 | accept (B=3920) | 6 / 6 |
| subject-79 | 239 / 5888 | 5872 / 5872 | refuse: root frame reaches stack probe boundary | 0 / 6 | 160 / 4000 | 3968 / 3968 | accept (B=3968) | 6 / 6 |
| subject-80 | 242 / 5968 | 5936 / 5936 | refuse: root frame reaches stack probe boundary | 0 / 6 | 162 / 4048 | 4016 / 4016 | refuse: root frame reaches stack probe boundary | 0 / 6 |
| subject-81 | 245 / 6032 | 6016 / 6016 | refuse: root frame reaches stack probe boundary | 0 / 6 | 164 / 4096 | 4064 / 4064 | refuse: root frame reaches stack probe boundary | 0 / 6 |
| subject-96 | 290 / 7120 | 7088 / 7088 | refuse: root frame reaches stack probe boundary | 0 / 6 | 194 / 4816 | 4784 / 4784 | refuse: root frame reaches stack probe boundary | 0 / 6 |
| subject-128 | 386 / 9424 | 9392 / 9392 | refuse: root frame reaches stack probe boundary | 0 / 6 | 258 / 6352 | 6320 / 6320 | refuse: root frame reaches stack probe boundary | 0 / 6 |
| unequal-2 | 20 / 640 | 608 / 608 | accept (B=608) | 9 / 9 | 5 / 272 | 256 / 256 | accept (B=256) | 9 / 9 |
| unequal-8 | 26 / 784 | 752 / 752 | accept (B=752) | 9 / 9 | 11 / 416 | 400 / 400 | accept (B=400) | 9 / 9 |
| unequal-32 | 50 / 1360 | 1328 / 1328 | accept (B=1328) | 9 / 9 | 35 / 992 | 976 / 976 | accept (B=976) | 9 / 9 |
| unequal-64 | 82 / 2128 | 2096 / 2096 | accept (B=2096) | 9 / 9 | 67 / 1760 | 1744 / 1744 | accept (B=1744) | 9 / 9 |
| unequal-128 | 146 / 3664 | 3632 / 3632 | accept (B=3632) | 9 / 9 | 131 / 3296 | 3280 / 3280 | accept (B=3280) | 9 / 9 |
| unequal-140 | 158 / 3952 | 3920 / 3920 | accept (B=3920) | 9 / 9 | 143 / 3584 | 3568 / 3568 | accept (B=3568) | 9 / 9 |
| unequal-150 | 168 / 4192 | 4160 / 4160 | refuse: root frame reaches stack probe boundary | 0 / 9 | 153 / 3824 | 3808 / 3808 | accept (B=3808) | 9 / 9 |
| unequal-156 | 174 / 4336 | 4304 / 4304 | refuse: root frame reaches stack probe boundary | 0 / 9 | 159 / 3968 | 3952 / 3952 | accept (B=3952) | 9 / 9 |
| unequal-157 | 175 / 4352 | 4336 / 4336 | refuse: root frame reaches stack probe boundary | 0 / 9 | 160 / 4000 | 3968 / 3968 | accept (B=3968) | 9 / 9 |
| unequal-158 | 176 / 4384 | 4352 / 4352 | refuse: root frame reaches stack probe boundary | 0 / 9 | 161 / 4016 | 4000 / 4000 | refuse: root frame reaches stack probe boundary | 0 / 9 |
| unequal-160 | 178 / 4432 | 4400 / 4400 | refuse: root frame reaches stack probe boundary | 0 / 9 | 163 / 4064 | 4048 / 4048 | refuse: root frame reaches stack probe boundary | 0 / 9 |
| unequal-200 | 218 / 5392 | 5360 / 5360 | refuse: root frame reaches stack probe boundary | 0 / 9 | 203 / 5024 | 5008 / 5008 | refuse: root frame reaches stack probe boundary | 0 / 9 |
| unequal-256 | 274 / 6736 | 6704 / 6704 | refuse: root frame reaches stack probe boundary | 0 / 9 | 259 / 6368 | 6352 / 6352 | refuse: root frame reaches stack probe boundary | 0 / 9 |
| held-1 | 11 / 416 | 400 / 400 | accept (B=400) | 9 / 9 | 4 / 256 | 224 / 224 | accept (B=224) | 9 / 9 |
| held-4 | 23 / 704 | 688 / 688 | accept (B=688) | 9 / 9 | 7 / 320 | 304 / 304 | accept (B=304) | 9 / 9 |
| held-8 | 39 / 1088 | 1072 / 1072 | accept (B=1072) | 9 / 9 | 11 / 416 | 400 / 400 | accept (B=400) | 9 / 9 |
| held-16 | 71 / 1856 | 1840 / 1840 | accept (B=1840) | 9 / 9 | 19 / 608 | 592 / 592 | accept (B=592) | 9 / 9 |
| held-32 | 135 / 3392 | 3376 / 3376 | accept (B=3376) | 9 / 9 | 35 / 992 | 976 / 976 | accept (B=976) | 9 / 9 |
| held-40 | 167 / 4160 | 4144 / 4144 | refuse: root frame reaches stack probe boundary | 0 / 9 | 43 / 1184 | 1168 / 1168 | accept (B=1168) | 9 / 9 |
| held-64 | 263 / 6464 | 6448 / 6448 | refuse: root frame reaches stack probe boundary | 0 / 9 | 67 / 1760 | 1744 / 1744 | accept (B=1744) | 9 / 9 |
| held-100 | 407 / 9920 | 9904 / 9904 | refuse: root frame reaches stack probe boundary | 0 / 9 | 103 / 2624 | 2608 / 2608 | accept (B=2608) | 9 / 9 |
| held-128 | 519 / 12608 | 12592 / 12592 | refuse: root frame reaches stack probe boundary | 0 / 9 | 131 / 3296 | 3280 / 3280 | accept (B=3280) | 9 / 9 |
| held-150 | 607 / 14720 | 14704 / 14704 | refuse: root frame reaches stack probe boundary | 0 / 9 | 153 / 3824 | 3808 / 3808 | accept (B=3808) | 9 / 9 |
| held-156 | 631 / 15296 | 15280 / 15280 | refuse: root frame reaches stack probe boundary | 0 / 9 | 159 / 3968 | 3952 / 3952 | accept (B=3952) | 9 / 9 |
| held-157 | 635 / 15392 | 15376 / 15376 | refuse: root frame reaches stack probe boundary | 0 / 9 | 160 / 4000 | 3968 / 3968 | accept (B=3968) | 9 / 9 |
| held-158 | 639 / 15488 | 15472 / 15472 | refuse: root frame reaches stack probe boundary | 0 / 9 | 161 / 4016 | 4000 / 4000 | refuse: root frame reaches stack probe boundary | 0 / 9 |
| held-160 | 647 / 15680 | 15664 / 15664 | refuse: root frame reaches stack probe boundary | 0 / 9 | 163 / 4064 | 4048 / 4048 | refuse: root frame reaches stack probe boundary | 0 / 9 |
| held-200 | 807 / 19520 | 19504 / 19504 | refuse: root frame reaches stack probe boundary | 0 / 9 | 203 / 5024 | 5008 / 5008 | refuse: root frame reaches stack probe boundary | 0 / 9 |
| held-256 | 1031 / 24896 | 24880 / 24880 | refuse: root frame reaches stack probe boundary | 0 / 9 | 259 / 6368 | 6352 / 6352 | refuse: root frame reaches stack probe boundary | 0 / 9 |
| calls-2 | 9 / 544 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 4 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 4 |
| calls-10 | 33 / 1632 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-20 | 63 / 2992 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-25 | 78 / 3680 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-26 | 81 / 3808 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-27 | 84 / 3952 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-28 | 87 / 4080 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-29 | 90 / 4224 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-32 | 99 / 4624 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-50 | 153 / 7072 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-100 | 303 / 13872 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-250 | 753 / 34272 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| calls-1000 | 3003 / 136272 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 | 5 / 352 | NOT MEASURED | refuse: emitter refusal: E3 h: two things with one name | 0 / 6 |
| chain-1 | 6 / 352 | 336 / 336 | accept (B=528) | 6 / 6 | 4 / 304 | 272 / 272 | accept (B=464) | 6 / 6 |
| chain-2 | 6 / 352 | 336 / 336 | accept (B=800) | 6 / 6 | 4 / 304 | 272 / 272 | accept (B=736) | 6 / 6 |
| chain-8 | 6 / 352 | 336 / 336 | accept (B=2432) | 6 / 6 | 4 / 304 | 272 / 272 | accept (B=2368) | 6 / 6 |
| chain-32 | 6 / 352 | 336 / 336 | accept (B=8960) | 6 / 6 | 4 / 304 | 272 / 272 | accept (B=8896) | 6 / 6 |
| chain-62 | 6 / 352 | 336 / 336 | accept (B=17120) | 6 / 6 | 4 / 304 | 272 / 272 | accept (B=17056) | 6 / 6 |
| chain-63 | 6 / 352 | 336 / 336 | accept (B=17392) | 6 / 6 | 4 / 304 | 272 / 272 | accept (B=17328) | 6 / 6 |
| chain-64 | 6 / 352 | 336 / 336 | accept (B=17472) | 4 / 6 | 4 / 304 | 272 / 272 | accept (B=17408) | 4 / 6 |
| chain-65 | 6 / 352 | 336 / 336 | accept (B=17472) | 4 / 6 | 4 / 304 | 272 / 272 | accept (B=17408) | 4 / 6 |
| calls-r1-2 | 9 / 544 | 528 / 528 | accept (B=784) | 6 / 6 | 5 / 352 | 336 / 336 | accept (B=592) | 6 / 6 |
| calls-r1-10 | 33 / 1632 | 1616 / 1616 | accept (B=1872) | 9 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-20 | 63 / 2992 | 2976 / 2976 | accept (B=3232) | 9 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-25 | 78 / 3680 | 3648 / 3648 | accept (B=3904) | 9 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-26 | 81 / 3808 | 3792 / 3792 | accept (B=4048) | 9 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-27 | 84 / 3952 | 3920 / 3920 | accept (B=4176) | 9 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-28 | 87 / 4080 | 4064 / 4064 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-29 | 90 / 4224 | 4192 / 4192 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-32 | 99 / 4624 | 4608 / 4608 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-50 | 153 / 7072 | 7056 / 7056 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-100 | 303 / 13872 | 13856 / 13856 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-250 | 753 / 34272 | 34256 / 34256 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
| calls-r1-1000 | 3003 / 136272 | 136256 / 136256 | refuse: root frame reaches stack probe boundary | 0 / 9 | 5 / 352 | 336 / 336 | accept (B=592) | 9 / 9 |
