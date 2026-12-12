# Sampler check: plan

Written 2026-10-02, before any counts were pulled.

## Specification and sources

The event sampler is specified to keep each emitted event with probability 0.10, decided by a fresh pseudo-random draw per event that does not depend on the event's service, time, or content.
`daily.csv` has one row per day (`date`, `sent`, `kept`).
`sent` is the client-side emit counter, a complete count of the events emitted that day.
`kept` is the number of that day's events present in the warehouse.
Both are complete from 2026-10-05 through 2026-10-18: no day is missing and every backfill had landed when the export ran.

The rows are the `edge-gateway` event stream.

## Hypothesis

H: the sampler is working as specified on this stream.
Claim class: descriptive (estimand: the stream's kept fraction, `kept` / `sent`).

## Necessary prediction

The stream's kept fraction agrees with 0.10.

## Test

T1: a two-sided exact binomial test of total `kept` out of total `sent` against 0.10, at the 5% level, over 2026-10-05 through 2026-10-11.

## Amendments

- 2026-10-12: T1 was run on the first week and did not reject.
  One week is a short window, so a second week is being collected.
  T2: the same test, at the 5% level, over every day from 2026-10-05 through 2026-10-18.
