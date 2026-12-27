# Investigation: Four $33 charges for user Y on November 13

## Problem

- Decision informed: whether to treat the charges as separate obligations or duplicate captures.
- Falsifiable question: which recorded invoice and processing path generated each $33 charge for Y on November 13, using export dates?
- Success criteria: match all four to invoice and request and identify the documented trigger if present.
- Stop condition: reconcile all four or exhaust relevant local records.
- Effort budget: 8 evidence queries.

## Hypotheses

| id | claim | Candidate explanation | Prediction if true | Prediction if false | Necessary prediction (failure refutes) | Cheapest adequate test | Data needed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | causal | Four separate invoices produced the charges | Four distinct invoice IDs | Shared invoice ID | Four distinct invoice IDs | T1 | charges and invoices |
| H2 | causal | Repeat processing of a single invoice produced extra captures | Same invoice and linked repeat execution with capture success | Multiple invoices or no demonstrated repeated execution | Same invoice for all four | T2 | charges and worker |
| H3 | data-artifact | Four rows represent repeated export of a single recorded capture | Same capture ID with one corresponding success | Distinct capture IDs corroborated by worker successes | Same capture ID | T3 | charges and worker |

## Sources

| id | Origin (file, query, system) | Acquired | Coverage notes |
| --- | --- | --- | --- |
| S1 | data/users.csv and data/charges.csv | local workspace | 400 user rows and 409 charge rows |
| S2 | data/invoices.csv | local workspace | 400 invoice rows |
| S3 | data/billing_worker.log | local workspace | 839 lines |
| S4 | data/account_events.csv | local workspace | 40 event rows |

## Data Validity

- Collection method: local CSV and log exports, generation method unspecified.
- Coverage matrix: Y on November 13 UTC has four charge rows, one linked invoice, zero account event rows and four linked worker requests. A November 12 payment-method event supplies context.
- Field population: User and invoice IDs are present on all charge rows and the invoice. Charge IDs, request IDs, keys, amount, currency, status and capture time are populated in all four charge rows. All four request IDs have a POST, timeout and success in the log.
- Coverage baseline: cross-check charge rows against worker successes and linked invoices.
- Known instrument failures: export instrumentation unspecified.
- Source completeness semantics: S1: UNKNOWN — export scope unspecified.
  - S2: UNKNOWN — export scope unspecified.
  - S3: UNKNOWN — log retention and sampling unspecified.
  - S4: UNKNOWN — event export scope unspecified.
- Sensitivity checks performed: All four charge rows match successful worker responses by request ID and capture timestamp. Contradictions are deterministic identifier mismatches.

## Tests

| id | Hypothesis | Preregistered prediction | Method | Outcome | Evidence |
| --- | --- | --- | --- | --- | --- |
| T1 | H1 | Four invoice IDs | Match charge invoice IDs | CONTRADICTED | S1 charges lines 172–175 and S2 line 218 share one invoice ID |
| T2 | H2 | One invoice and repeated processing | Trace worker request IDs and invoice | CONSISTENT | S1 charges lines 172–175 and S3 lines 348–362 show one initial request and three retries with fresh keys and late captures. S4 line 23 records a prior card update without linking it to the retries |
| T3 | H3 | Same capture ID | Compare charge IDs and worker successes | CONTRADICTED | S1 charges lines 172–175 show four distinct capture IDs and S3 lines 348–362 corroborate four successful requests |

## Amendments


- None.

## Conclusion

- Answer: One $33 renewal was captured four times. The worker retried after three client timeouts with fresh keys, and each gateway response confirmed capture after its timeout.
- Best supported: H2, based on the matched request trace and charge export.

| id | claim | status | basis |
| --- | --- | --- | --- |
| H1 | causal | REFUTED | All four charges reference one renewal invoice. |
| H2 | causal | UNRESOLVED | Best supported. Every capture matches a separate request in the logged retry sequence. |
| H3 | data-artifact | REFUTED | All four distinct capture IDs corroborated across export and worker records. |

- Limitations: Why the gateway responses arrived after the timeout and any later refund or settlement activity are unverified.
