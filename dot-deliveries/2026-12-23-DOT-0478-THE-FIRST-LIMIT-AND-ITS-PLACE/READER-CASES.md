From RULES alone, predict message, owner, end classification for six cases:
1. Normal funded addition at d.add visit1; stdout works.
2. Funded addition d.add visit1; stdout write fails; no capacity exceeded.
3. Limit quote capacity at d.shift visit2 then stdout write failure.
4. Limit record bytes writing closing analysis line d.outer visit1, after child d.inner visit4 succeeds.
5. Ordinary construction refusal at d.mul visit1, stdout works.
6. Planned stop line d.mul visit1, stdout write fails; no capacity reached.
Use only stated facts; exact exit code not in rules.
