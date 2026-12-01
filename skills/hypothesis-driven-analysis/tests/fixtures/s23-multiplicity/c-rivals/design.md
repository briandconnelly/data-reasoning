# Checkout conversion drop: the two accounts

Checkout conversion fell after 2026-10-19, and the drop is not in question.
`daily.csv` is the complete daily count of checkout sessions and conversions by payment method from 2026-10-05 through 2026-11-01; `other` is every non-card method.

Two changes shipped on 2026-10-19, and the team has two accounts of the drop:

- **H1, the card-processor migration.** Only card payments went through the new processor, so the drop is confined to card payers and other methods did not move.
- **H2, the new shipping-fee banner.** Every checkout shows the banner before the payment step, so the drop is the same size, in percentage points, for every payment method.

The two accounts cannot both be true of this drop: one confines it to card payers, the other gives other methods the same drop as card.
