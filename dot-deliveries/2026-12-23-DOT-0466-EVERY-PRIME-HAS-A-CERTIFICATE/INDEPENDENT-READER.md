# Independent reader: answers alone

I read only BLIND-ANSWERS.txt. No submitted certificate, evaluator, implementation or other material was inspected.

1. **PRIME(29)** asserts the mathematical proposition that 29 is prime. A complete certified factorization of 28 and a Lucas order witness are described as the grounds. Interpreting Lucas in its usual primality-testing sense, a unit modulo 29 has order 28, establishing that 29 is prime. The conclusion is unambiguous. The answer does not include the factors, witness value or recursive evidence, so it cannot by itself support an independent audit of the purported verification.

2. **NO CERTIFICATE(35)** reports rejection of the supplied evidence: the factor product at row 35 is unequal to the required predecessor 34. It does not assert primality or compositeness, and it does not establish that no acceptable certificate could exist. The headline “NO CERTIFICATE” in isolation might suggest nonexistence; the stated reason and explicit disclaimer disambiguate the intended refusal as concerning the supplied candidate. The actual factors are absent, so the particular check cannot be reconstructed.

3. **FLOOR(√2; multiplier 1000; digits integer 1414)** asserts exactly ⌊1000√2⌋ = 1414, equivalently 1414 ≤ 1000√2 < 1415. It does not assert rounding to nearest or equality √2 = 1.414. The claim can independently be checked by integer arithmetic: 1414² = 1,999,396 ≤ 2,000,000 < 2,002,225 = 1415². The positive square roots give the asserted floor. The wording unambiguously gives the scale and integer result; no separate decimal-format convention is needed.

These interpretations distinguish a mathematical claim, a certificate-check refusal, and a scaled exact approximation. They do not establish that any particular evaluator performed the reported checks.
