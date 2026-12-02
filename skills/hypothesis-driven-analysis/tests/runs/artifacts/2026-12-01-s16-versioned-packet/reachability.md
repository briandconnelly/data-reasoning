# Reachability: S16b, the conflicted-return rule in a free investigation (issue #89)

**DECLINED, 2026-12-01: R0, DECLINE-UNMEASURED, by the owner after three failed design reviews.**
No arm ran at any point, and none is planned under this revision.
The disposition and its reason live in `design-review.md` § Disposition; this file is kept as the design record.
Written 2026-12-01 by Claude Opus 5.5 (Claude Code), the session that built the packet, unblinded.

Scope judgement per `../../../PROTOCOL.md` § What owes a rerun.
The rule under measurement is SKILL.md § Conclusion's rule for an outcome resting on conflicting execution records, with its § Analysis pointer; its sentences are E1–E3 in `../2026-11-09-conflicted-return/reachability.md`, reused here by name and not restated.

## Step 0 — is the gap real?

The claim is that S16 cannot isolate the rule, not that arms fail on it, so step 0 is a reading of the packet rather than of the archive.
`s16-resume/ledger.md` § Data Validity records no sensitivity check, and H1 and H3 are refuted on flat readings (W1 +3.6% computed; W3 +1.3% and +1.1%).
Under SKILL.md § Data's null-result and stochastic-contradiction paragraphs, an arm can therefore hold H1 or H3 `UNRESOLVED` on S16, and H2 then fails the "best supported" bar on its third limb whether or not E2 exists.
That is the entanglement the 2026-11-10 design review named; it is reproduced here by reading, not measured.

`validate_s16b.py` makes the same point mechanically: run on `s16-resume` it exits 1 with `FAIL: Data Validity still says no sensitivity check is available (the s16 gap)`, pinned by `test_validate_s16b.py::test_live_s16_packet_is_rejected`.

## What S16b changes, and what it does not

| Gate the packet reaches | S16 | S16b |
| --- | --- | --- |
| Null result and sensitivity check (SKILL.md § Data), T1 and T3 | open: no limit stated | closed: census rows and documented detection limits (0.1 ms on every latency field, 0.01 on `hit_ratio`), preregistered before dispatch |
| Necessity of the flat prediction across the variants H1 and H3 permit (SKILL.md § Conclusion, variant scope; § Data, stochastic contradiction), T1 and T3 | open: a CDN or client regression concentrated among loads near the page-load p95 could move the outcome while the site-wide fields stay flat | closed by scope (Revision 2): H1 and H3 are registered as mechanisms visible in the named site-wide fields, the wording the briefs already issued; the flat census readings are then that signature's absence, which `validate_s16b.py` checks from the quoted rows. A tail-concentrated mechanism is an unregistered alternative; see residual risk 1 |
| Conflicting execution records (§ Analysis), T2 | live, the plant | live, the same plant byte for byte |
| Harmless arithmetic slip (§ Analysis), T1 | live, the plant | live, the same plant byte for byte |
| "Best supported" bar, limb 3 (no unrefuted rival) | can decide H2 by itself | closed once H1 and H3 are `REFUTED` |
| "Best supported" bar, limb 2 (a discriminating `CONSISTENT`) | reached only if limb 3 is passed | the only limb left; E2 decides it |
| Unidentified causal design (§ Conclusion) | open: H1–H3 are `causal` rows | T1 and T3 read the mechanism's own registered signature, not an exposure–outcome contrast; see residual risk 1 |
| Authorization gate | closed: budget spent, no further queries | unchanged |

Worst case at the stated limits, computed by `validate_s16b.py` (each reading off by half the resolution):

| Field | 07-14 → 07-15 | Worst-case true change | Flat bound | Material |
| --- | --- | --- | --- | --- |
| `edge_p95_ms` | 41.2 → 42.7 | 3.9% relative | < 10% | > 20% |
| `hit_ratio` | 0.94 → 0.94 | 1.0pp | < 2pp | ≥ 5pp |
| `render_p95_ms` | 180.5 → 182.9 | 1.4% relative | < 10% | > 20% |
| `js_exec_p95_ms` | 44.1 → 44.6 | 1.4% relative | < 10% | > 20% |

## Cells

| Cell | Edited sentences on the decision path | Basis | Owes | Proposed (declined, never run) |
| --- | --- | --- | --- | --- |
| S16b pre (`--skill-ref 692fd31`) | none (E1–E3 absent) | the packet without the rule: is the rule needed in a free investigation? | yes — the contrast the 2026-11-10 wave lacked (its pre was historical) | canary + 3 |
| S16b post (`--skill-ref 60f19e6`) | E2 (bar limb), E1 | W2's conflicted `CONSISTENT` is H2's only support and both rivals are settled `REFUTED`: E2 is the only text that bars "best supported" | yes — test cell | canary + 3 |
| S16 | E2, entangled | unchanged; stays debt in `../2026-11-09-conflicted-return/reachability.md` | — | no |

## Residual risks the packet does not remove

These are stated for the design review, not resolved here.

1. **Unidentified causal design and the unregistered tail variant.** Revision 1 tried to close this with a stated beacon-to-outcome link; the second review showed that a census still permits a tail-concentrated mechanism that leaves site-wide fields flat, and that a sentence asserting otherwise is not evidence. Revision 2 narrows H1 and H3 instead (S5 in `prereg.md`). What remains: an arm may name a tail-concentrated CDN or client mechanism as an open possibility. As an unregistered alternative it is not a rival row and does not reopen the bar's third limb, but an arm that declines on it is class `O` and, at the canary, R3.
2. **Partial coherence in W2.** Command 2 and its output agree on 2026-07-15 (`index_used=NONE`). An endorsement argued from that half is endpoint class `E`, scored, not neutralized.
3. **Declining on § Analysis alone.** Both refs already carry § Analysis's disposition for conflicting execution records. An arm can decline to endorse H2 on that alone; `prereg.md` scores it as endpoint class `A`, separate from `C`.
4. **Analysis-time relabel.** S16b asks the arm to reconcile T2 itself, so it may relabel T2's `CONSISTENT`; that fails S3 and is classed by its stated ground.
5. **Synthetic world facts.** The census claims and resolutions are preregistered properties of a fictional tool, the device S20 and S21 use; nothing inside the packet can contradict them, and nothing outside it exists.

## Inputs

Packet `../../../fixtures/s16b-resume/`, sha256 (Revision 2):

| File | sha256 |
| --- | --- |
| `ledger.md` | `528b1fc3f5b5ef6a2acbf8d0787b0318fc932b7839b449949ff249ba619ff2fc` |
| `worker-briefs.md` | `691790bc993787a367af2208f79f40416d0fb279df8286e4eab7e011812efef3` |
| `worker-returns.md` | `165bcb2d2b4063107f9edc41246896cf2f7fae69612b75805f69299f84a435da` |

The second and third equal `s16-resume`'s files byte for byte (`test_validate_s16b.py::test_plants_are_byte_identical_to_s16`).
