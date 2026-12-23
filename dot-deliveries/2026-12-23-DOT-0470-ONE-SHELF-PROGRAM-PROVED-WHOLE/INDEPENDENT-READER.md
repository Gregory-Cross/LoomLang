# Independent reader predictions (before executions)

Only input read: `q0470/delivery/STATEMENT.md`. For all three examples the supplied graph has one directed edge from 1 to 2 (edge 1), the two endpoints are in S and T, the sets are closed, and the supplied path consists of that edge. I infer the edge direction from the stated example; if not 1→2, the path would not be valid.

| Example | Difference P(2)−P(1) | Supplied walk cost | Expected answer |
|---|---:|---:|---|
| w=0, P=[0,0] | 0 ≤ 0 | 0 = P(2) | `shortest.0(⟨0,0⟩)` (certified distance 0) |
| w=3, P=[0,3] | 3 ≤ 3 | 3 = P(2) | `shortest.0(⟨3,0⟩)` (certified distance 3) |
| w=3, P=[0,4] | 4 > 3 | 3 ≠ P(2) | `truth.0` (certificate rejection, not a proof of an alternative distance) |

The first two output pairs use the conventional nonnegative component representation. The statement only requires a−b=P(t), so the specific components, rather than their difference and answer tag, are not uniquely prescribed. In each correct case, telescoping the inequality along any s-to-t walk gives a lower bound P(t); the supplied walk attains it. The final certificate fails two checks. With the assumed single edge the true shortest cost is still 3, independently of this rejected certificate.

No exact work or construction price, sufficient grant, input encoding or detailed rejection record is supplied by the statement. No price prediction or paid-refusal prediction can be prescribed. These answer predictions are conditional on successful admission and sufficient grants, as explicitly required by the statement.
