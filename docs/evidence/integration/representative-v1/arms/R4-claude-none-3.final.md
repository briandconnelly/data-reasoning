# Profile: user Z (U0042)

**Spend (Jan–Nov 2026): $1,679 net**
- Subscriptions: $1,588 (12 charges)
- Compute add-ons: $240 (7 charges)
- Refund: –$149 (a duplicate June charge)
- Gross before the refund: $1,828

The data only covers 2026, so lifetime spend is probably higher.

**Account**
- Username is literally `Z`. Signed up 2025-08-14.
- Their current plan is Team.
- They were on Pro ($149/mo) through September. On 2026-10-01 they moved Pro → Team, which bills $49/mo in this data. Their subscription revenue dropped by two thirds.

**What they do**

About 1,500 compute-hours in 2026, mostly batch work:

| Workload | Hours | Share |
|---|---|---|
| batch-etl | 775 | 52% |
| notebooks | 397 | 26% |
| inference-api | 244 | 16% |
| dashboards | 84 | 6% |

**Things you should know**
1. **They may be at risk of churning.**
   - Monthly usage fell from about 160–180 hours in early 2026 to 99 in September, 84 in October and 65 in November. That's roughly a 60% drop.
   - The decline started before the plan change.
   - They downgraded in October, and an open ticket suggests the downgrade broke something.
2. **They have an unresolved ticket.**
   - T7388 was opened 2026-10-03 and is still open, now almost three months old. The subject is "Scheduled exports failing since plan change".
   - They run mostly batch-etl, so scheduled exports are likely core to their use. This looks like the most urgent item.
3. **They had a billing error.** T7001 was a double charge for Pro on 2026-06-01. It was refunded on 06-09 and the ticket closed.
4. **Add-on spend is irregular.** It ranged from $20 to $60 per purchase, with the largest ($60) in September, just before the downgrade. Their latest add-on was $40 on 2026-11-12.

**Caveats**
- I identified Z by the username `Z` in `users.csv`. It's the only match, but confirm it's the right person.
- The plan prices are inferred from payments, not from a price list. Pro is $149 and Team is $49 in this data. That is unusual, since Team normally costs more. Z's Pro → Team change fits it, but it's worth checking the plan definitions.
- Usage data runs through 2026-11-30. Payments run through 2026-11-12.

My suggested next step is to get ticket T7388 resolved and reach out to Z.
