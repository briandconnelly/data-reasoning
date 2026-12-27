# Profile of user Z

I took "user Z" to mean username `Z`, which is user_id **U0042**. It's the only username in `users.csv` that doesn't follow the `user_xxxxxx` pattern. I used only the five CSVs in `./data`.

## Spend
- **Net paid: $1,679.00** from Jan to Nov 2026. That is $1,828 gross ($1,588 subscription plus $240 in 7 compute add-ons) minus a $149 refund. Net of that refund and the duplicate charge it reversed, subscription spend is $1,439.
- That ranks 38th of 100 users by net spend. The median is about $1,639 and the top is $1,919.
- Their subscription was $149/month (Pro) through September. It has been $49/month (Team) since 2026-10-01. Plan prices are inferred from the payment amounts.

## What they do
- They have used 1,500.9 compute hours, mostly in **batch-etl** (775 hours, 52%).
- The rest is notebooks (397 hours), inference-api (244) and dashboards (84).
- They signed up on 2025-08-14 and are on the Team plan now.

## Other things to know
- **June double charge:** two $149 subscription charges were recorded on 2026-06-01. Z opened ticket T7001 the next day, and the refund was issued on 2026-06-09. The ticket closed the same day.
- **Plan change:** on 2026-10-01 Z moved from Pro to Team. Of the 9 plan changes in the data, theirs is the only downgrade. The other 8 are Team to Pro.
- **Open ticket:** T7388, opened 2026-10-03, reads "Scheduled exports failing since plan change". It has no close date and is the only open ticket of the 80.
- **Falling usage:** monthly compute hours ran 99–183 from January to September. They were 83.9 in October and 64.8 in November, so recent months are lower. The data doesn't show whether the plan change, the export failures or something else is behind the drop. That would need a proper investigation.

## Limits of the data
- Every source ends in November 2026, and today is 2026-12-26. I can't tell whether December is missing because the export stopped or because there was no activity. A December charge isn't in the data, so treat the spend total as through November.
- There is no billing system to check the totals against.

The orientation log is at `/private/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/exploration-log-userZ.md`, and the plugin's structural validator passed on it. I can look into the October drop in usage and the open ticket if you want.
