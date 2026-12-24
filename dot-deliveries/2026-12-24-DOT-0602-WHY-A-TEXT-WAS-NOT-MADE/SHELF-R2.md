Original proposed 07 shape generation stopped at an assertion:
its admitted pool has no empty tuple, unlike 14. This is a
generation mistake, not an emitter or runtime refusal. Freeze
the exact correction: add a uniquely named admitted empty tuple
when absent, then add option.none as before. Do not change 14,
the prior fallback experiment, program logic or prediction.
The purpose stays explicit changed unmatched-result interface.
