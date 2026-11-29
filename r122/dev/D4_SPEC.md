# R122 D4 specification (Claude Code, 29 Nov 2026): the one disclosed further configuration

**Written after D1–D3 had run and been seen.** This is the "at most one further disclosed configuration" that
PREREGISTRATION §3 allows. This file and its runner are pushed **before D4 runs**.

## What D1–D3 showed (development plants; seen text)
| ID | Table | U exact | U ≥ 90 | G ≥ 90 | Eligible (U ≥ 90 ≥ 31) |
|---|---|---|---|---|---|
| V1 | S105 inherited | 15 | 33 | 6 | — |
| D1 | QV | 7 | 24 | **20** | no |
| D2 | M(0.5) | 18 | 31 | 5 | yes |
| D3 | M(0.75) | 12 | 30 | 17 | no |

**What this shows.** The log-linear mixture M(w) trades one form for the other: the U and G recovery figures move in
opposite directions as the weight changes. M(w) adds the two models' log scores, so a quadgram that either model finds
rare is penalised. Respelled text needs quadgrams that QP finds rare, and plain text needs quadgrams that QV dilutes.

## D4
**Table:** a probability-space mixture with equal weights,

T(q) = round(10⁴ · log10(½ · 10^(QP[q]/10⁴) + ½ · 10^(QV[q]/10⁴))),

computed with `logaddexp` in `r122/dev122_d4.py` (sha256 4d95f82243587ee41f93440a2d4d1a351df03a737248ea87948b66428b28fd5f).

**Why.** T(q) is high when **either** model finds q likely. That is the score of a text drawn from "plain or respelled",
rather than the compromise M(w) makes. Plain text loses at most log10 2 ≈ 0.30 per quadgram, a near-constant offset.

**Everything else is unchanged:**
- the same 80 plants, cipher parameters and per-plant solver seeds (R120's `solve_one`);
- K3 × R4 = 10 × 6, no polish;
- the same bounded budget (`budgets/CONFIG_BUDGET.json`);
- the **same selection rule and dev targets** (`select122.py` already lists D4): eligible if U ≥ 90 ≥ 31; dev score = U
  exact + G ≥ 90; targets G ≥ 90 ≥ 20, U ≥ 90 ≥ 31, U exact ≥ 13.

**No further configuration follows D4**, whatever it shows. If D4 does not meet all three targets, R122 is NO_DEV_PASS.

**Disclosure for the result.** D4 was chosen after D1–D3 were seen, on the same development plants. Any pass is
therefore development evidence only. R123's fresh acceptance books are what would test it.
