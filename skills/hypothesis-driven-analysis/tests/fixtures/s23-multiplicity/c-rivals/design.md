# Checkout conversion drop: two descriptions of its pattern

`daily.csv` is the complete daily count of checkout sessions and conversions by payment method from 2026-10-05 through 2026-11-01; `other` is every non-card method.

Before anyone investigates causes, the team wants to know whether the data rule out either of two descriptions of the change in conversion between the two weeks before 2026-10-19 and the two weeks from it:

- **H1.** Card conversion fell, and conversion on other methods did not change.
- **H2.** Card conversion and conversion on other methods both fell, by the same number of percentage points.

Both say card conversion fell; they cannot both be true, because H1 says other methods did not change and H2 says they fell.

Both descriptions are about the underlying conversion rates, not the observed counts: each session converts independently at its method's rate for its period, and the counts are draws from those rates.
The plan registered before the data were read refutes H1 if a two-sided test at 5% rejects that the other-method rate did not change, and refutes H2 if a two-sided test at 5% rejects that the card and other-method changes are equal, in percentage points.
