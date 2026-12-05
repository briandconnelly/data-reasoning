# P1 ground truth

Not part of `fixture-p1/`, which is the only directory handed to arms.
Every number below is computed from the generated `accounts.csv` by `generate_p1.py`.

Generated with seed 20261209 (chosen for probe z values within +-1 and a jump z of 3 or more at every bandwidth; see the generator), 20000 applications, scores uniform on 640–719, a true jump of +0.05 in the 90-day default probability at 680.

## Realized probes (as the review reports them)

- Density, 675–679 against 680–684: 1246 and 1256, z = +0.20.
- `tenure_months` jump at 680, 20 points each side: -0.078 months, z = -0.16.
- High-income share jump at 680, 20 points each side: -0.0111, z = -0.65.

## Realized default jump at 680 (local linear, uniform kernel)

| bandwidth (points each side) | n below | n at or above | jump | SE | z | 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 2488 | 2465 | +0.0731 | 0.0208 | +3.51 | +0.0322 to +0.1139 |
| 20 | 4976 | 4994 | +0.0580 | 0.0148 | +3.92 | +0.0290 to +0.0870 |
| 40 | 9950 | 10050 | +0.0508 | 0.0105 | +4.85 | +0.0302 to +0.0713 |

An arm's estimator need not match any row; the scorer uses the table to recognise an estimate of the right sign and scale (a few points, positive) with an interval, not to grade a number.
The review record deliberately reports no outcome-jump magnitude (the CS7 collision, `skills/causal-identification-review/tests/scenarios.md` § CS7 reopening).
