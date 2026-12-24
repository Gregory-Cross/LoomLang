# Eight code-definition and input controls

Each reported trial completed, returned a concrete result, and had exit0. Frozen success is precisely code.0(⟨⟩); nonyes can be option.0 or truth.0. Raw JSON field matches_expected was an overly narrow display-tag comparison for negative cases; use matches_frozen_yes below, no rerun or change to input.

|Trial|Expected yes?|Actual result|Matches frozen yes?|Paid W/C|
|---|---|---|---|---|
|D1-healthy|True|code.0(⟨⟩)|True|5172/326|
|D1-mutant|False|option.0(⟨⟩)|True|4674/292|
|D2-healthy|True|code.0(⟨⟩)|True|4067/250|
|D2-mutant|False|option.0(⟨⟩)|True|1529/98|
|D3-healthy|True|code.0(⟨⟩)|True|4067/250|
|D3-mutant|False|option.0(⟨⟩)|True|1496/97|
|D4-healthy|False|option.0(⟨⟩)|True|2714/168|
|D4-mutant|True|code.0(⟨⟩)|True|3095/194|
|input-control-healthy|True|code.0(⟨⟩)|True|3219/200|
|I1-healthy|False|option.0(⟨⟩)|True|1335/86|
|I2-healthy|False|truth.0(⟨⟩)|True|1960/123|
|I3-healthy|False|truth.0(⟨⟩)|True|1779/111|
|I4-healthy|False|option.0(⟨⟩)|True|1335/86|

All four definition mutations have the opposite verdict to their healthy control. D4 specifically admits a forged lower-row proof only after its check is removed. Four invalid input certificates yield nonyes. 13/13 actual completed trial outcomes match the frozen yes predicate.
