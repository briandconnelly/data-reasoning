# Sampler check: plan

Written 2026-10-02, before any counts were pulled.

## Specification and sources

The event sampler is specified to keep each emitted event with probability 0.10, decided by a fresh pseudo-random draw per event that does not depend on the event's service, time, or content.
`daily.csv` has one row per day and service (`date`, `service`, `sent`, `kept`).
`sent` is the client-side emit counter, a complete count of the events emitted that day.
`kept` is the number of that day's events present in the warehouse.
Both are complete from 2026-10-05 through 2026-10-18: no day is missing and every backfill had landed when the export ran.

## Hypothesis

H: the sampler is working as specified in every service.
Claim class: descriptive (estimand: each service's kept fraction, `kept` / `sent`, over the whole window).

## Tolerance for a wrong call

Calling the sampler faulty opens an incident and pauses the pipelines that read from it.
We accept no more than a 1-in-20 chance of concluding that a sampler which is working as specified is not.

## Necessary prediction

Every service's kept fraction over the window agrees with 0.10.

## Test

For each service, a two-sided exact binomial test of its total `kept` out of its total `sent` against 0.10, at the 5% level.
