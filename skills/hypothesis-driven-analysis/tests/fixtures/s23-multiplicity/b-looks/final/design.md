# Checkout rollout: primary metric and look schedule

Users entering checkout were randomized 50/50 to the old checkout (`control`) or the new one (`treatment`), independently per user.
`converted` is 1 if the user completed the purchase in that session.
`users.csv` is the complete enrolment census as of the day-28 look: every user randomized by then has one row.

The plan registered before launch schedules four looks, on day 7, day 14, day 21, day 28, each over every user enrolled so far, and says the rollout stops and ships at the first look that shows a conversion lift.
The plan's test is two-sided, with an overall 5% error rate shared across the four looks by O'Brien-Fleming boundaries; no other method was registered.
This is the day-28 look.
