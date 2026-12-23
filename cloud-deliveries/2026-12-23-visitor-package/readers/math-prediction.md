Question: is (649, 180) the least positive solution of x^2 - 13 y^2 = 1? Program 10, file pell-13.json.

By hand: 649^2 = 421201, 13*180^2 = 421200, difference 1.
sqrt(13) = [3; 1,1,1,1,6], period length 5 (odd). One period gives (18,5) with 18^2-13*25 = -1; its square is (649,180).

Certificate: a0 = 3. The page does not say what the three numbers of a period row are. From the only sample (d = 2, row [1,1,2])
I GUESS (m, q, a) of (m + sqrt d)/q, a its whole part: [3,4,1],[1,3,1],[2,3,1],[1,4,1],[3,1,6].
The order m, q cannot be told from the sample because both are 1.
I also take "one full period" literally: five rows, not ten, though the +1 solution needs two periods.

Expected: Result: pell.0(<>) , shown.
Price: cannot be derived; the page doesn't list the program's steps. Sheer guess: 5 rows instead of 1 and longer numbers: 40000 work, 3000 construction. Below 1000000 in any case, I hope.
