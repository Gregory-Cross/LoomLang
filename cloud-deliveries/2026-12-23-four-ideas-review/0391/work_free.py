"""The five stress stores of the study, built from its report."""
def families(n=10000):
    one = ("n", "1")
    return {"equal-copies": ({**{i: one for i in range(n)}, n: ("t", list(range(n)))}, [n]), "equal-shared": ({0: one, 1: ("t", [0] * n)}, [1]),
            "distinct": ({**{i: ("n", str(i)) for i in range(n)}, n: ("t", list(range(n)))}, [n]),
            "depth": ({0: one, **{i: ("t", [i - 1] * 2) for i in range(1, n + 1)}}, [n]),
            "wide-chain": ({0: one, **{i: ("t", [i - 1] * 100) for i in range(1, 1001)}}, [1000])}
