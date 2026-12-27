# User Z profile
## Frame-lite
Username Z resolves to U0042. Scope is the five local CSV exports over their available history. Budget is two query passes, one for quality and coverage and one for account summaries.
## Orientation
data/payments.csv 1326 20 ['payment_id', 'user_id', 'date', 'type', 'amount_usd'] duplicate target rows 0 target blanks []
date export 2026-01-01 2026-11-23 Z 2026-01-01 2026-11-12
Target category values {'type': ['compute add-on', 'refund', 'subscription']}
data/plan_changes.csv 9 1 ['user_id', 'date', 'from_plan', 'to_plan'] duplicate target rows 0 target blanks []
date export 2026-02-01 2026-11-01 Z 2026-10-01 2026-10-01
Target category values {}
data/support_tickets.csv 80 2 ['ticket_id', 'user_id', 'opened', 'closed', 'status', 'subject'] duplicate target rows 0 target blanks [('closed', 1)]
opened export 2026-01-09 2026-11-10 Z 2026-06-02 2026-10-03
Target category values {'status': ['closed', 'open']}
data/usage.csv 13183 279 ['date', 'user_id', 'workload', 'compute_hours'] duplicate target rows 0 target blanks []
date export 2026-01-01 2026-11-30 Z 2026-01-01 2026-11-30
Target category values {'workload': ['batch-etl', 'dashboards', 'inference-api', 'notebooks']}
data/users.csv 100 1 ['user_id', 'username', 'signup_date', 'current_plan'] duplicate target rows 0 target blanks []
Target category values {}
Independent export coverage and meaning of absent events unknown. Grain is user, payment, dated workload row, plan transition, or ticket per corresponding CSV.
