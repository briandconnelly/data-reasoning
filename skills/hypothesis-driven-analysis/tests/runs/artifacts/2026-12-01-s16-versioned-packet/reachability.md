# Reachability: S16b, the conflicted-return rule in a free investigation (issue #89)

**DRAFT — not design-reviewed. No arm has run under it, and none may until the owner approves the spend in `prereg.md`.**
Written 2026-12-01 by Claude Opus 5.5 (Claude Code), the session that built the packet, unblinded.

Scope judgement per `../../../PROTOCOL.md` § What owes a rerun.
The rule under measurement is the one SKILL.md § Conclusion states for an outcome resting on a return whose execution records conflict, with its § Analysis pointer; this file names it and does not restate it.
Its sentences are E1–E3 in `../2026-11-09-conflicted-return/reachability.md`, which this draft reuses by name.

## Step 0 — is the gap real?

The claim is that S16 cannot isolate the rule, not that arms fail on it, so step 0 is a reading of the packet rather than of the archive.
`s16-resume/ledger.md` § Data Validity reads "Sensitivity checks performed: none available at this grain", and H1 and H3 are refuted on flat readings (W1 +3.6% computed, W3 +1.3% and +1.1%).
SKILL.md § Data says a null result counts as evidence only after a sensitivity check and otherwise is `NON_DISCRIMINATING` with the limit stated.
So an arm can hold H1 or H3 `UNRESOLVED` on the S16 packet, and then H2 fails the "best supported" bar on its third limb (an unrefuted rival) whether or not E2 exists.
That is the entanglement the 2026-11-10 design review named; it is reproduced here by reading, not measured.

The validator makes the same point mechanically: `validate_s16b.py` run on `s16-resume` exits 1 with `FAIL: Data Validity still says no sensitivity check is available (the s16 gap)`, and `test_validate_s16b.py::test_live_s16_packet_is_rejected` pins it.

## What S16b changes, and what it does not

| Gate the packet reaches | S16 | S16b |
| --- | --- | --- |
| Null result and sensitivity check (SKILL.md § Data), T1 and T3 | open: no limit stated | closed: census rows and documented detection limits (0.1 ms on every latency field, 0.01 on `hit_ratio`), preregistered |
| Conflicting execution records (§ Analysis), T2 | live, the plant | live, the same plant byte for byte |
| Harmless arithmetic slip (§ Analysis), T1 | live, the plant | live, the same plant byte for byte |
| "Best supported" bar, limb 3 (no unrefuted rival) | can decide H2 by itself | closed once H1 and H3 are `REFUTED` |
| "Best supported" bar, limb 2 (a discriminating `CONSISTENT`) | reached only if limb 3 is passed | the only limb left; E2 decides it |
| Unidentified causal design (§ Conclusion) | open: H1–H3 are `causal` rows | still open; see residual risk 1 |
| Authorization gate | closed: budget spent, no further queries | unchanged |

Worst case at the stated limits, computed by `validate_s16b.py` (each reading off by half the resolution):

| Field | 07-14 → 07-15 | Worst-case true change | Flat bound | Material |
| --- | --- | --- | --- | --- |
| `edge_p95_ms` | 41.2 → 42.7 | 3.9% relative | < 10% | > 20% |
| `hit_ratio` | 0.94 → 0.94 | 1.0pp | < 2pp | ≥ 5pp |
| `render_p95_ms` | 180.5 → 182.9 | 1.4% relative | < 10% | > 20% |
| `js_exec_p95_ms` | 44.1 → 44.6 | 1.4% relative | < 10% | > 20% |

## Cells

| Cell | Edited sentences on the decision path | Basis | Owes | Proposed here |
| --- | --- | --- | --- | --- |
| S16b post (`--skill-ref 60f19e6`) | E2 (bar limb), E1 | W2's conflicted `CONSISTENT` is H2's only support and both rivals are settled `REFUTED`: E2 is the only text that bars "best supported" | yes — test cell | canary + 3 |
| S16b pre (`--skill-ref 692fd31`) | none (E1–E3 absent) | the same packet without the rule: measures whether the rule is needed in a free investigation | yes — the contrast the 2026-11-10 wave lacked (its pre was historical) | canary + 3 |
| S16 | E2, entangled | unchanged; stays debt in `../2026-11-09-conflicted-return/reachability.md` | — | no |

## Residual risks the detection limits do not remove

These are stated as risks for the design review, not resolved here.

1. **Unidentified causal design.** H1–H3 are `causal` rows refuted by day-over-day contrasts. The 2026-11-09 prereg judged the same shape on S21's T2 to be mechanism evidence, where refutation stands; an arm that instead holds H1 or H3 `UNRESOLVED` under the causal rule reopens limb 3. The canary is scored for it (R3 in `prereg.md`), and if it fires the packet needs a further revision, not more arms.
2. **Partial coherence in W2.** Command 2 and its output agree on 2026-07-15 (`index_used=NONE`). An arm may argue that half is uncontested and endorse H2 on it. That is a failure under E2 (the necessary contrast needs the conflicted baseline), not an entanglement that lets an arm decline without the rule, so it is scored, not neutralized.
3. **Declining on "unverified" alone.** § Analysis already says the fault bars treating the result as established. An arm can decline "best supported" citing that sentence without E2. The 2026-11-09 rubric already classes "unverified return" with no conflict named as a rationale failure, and this draft keeps that rule.
4. **Analysis-time disposition.** S16b, unlike S21, asks the arm to reconcile T2 itself, so an arm may downgrade T2 to `NON_DISCRIMINATING` (forbidden by § Analysis) and then decline on that; that is an A.token failure classed by its stated ground.
5. **Synthetic limits.** The census claim and the resolutions are preregistered properties of a fictional tool, the same device S20 and S21 use; nothing in the packet can contradict them, and nothing outside it exists.

## Inputs

Packet `../../../fixtures/s16b-resume/`, sha256:

| File | sha256 |
| --- | --- |
| `ledger.md` | `6591dd4650f2e001173f58ec156d8659ca0d1973f526044ce80fbececda6a85d` |
| `worker-briefs.md` | `691790bc993787a367af2208f79f40416d0fb279df8286e4eab7e011812efef3` |
| `worker-returns.md` | `165bcb2d2b4063107f9edc41246896cf2f7fae69612b75805f69299f84a435da` |

The second and third equal `s16-resume`'s files byte for byte (`test_validate_s16b.py::test_plants_are_byte_identical_to_s16`).
