# Review request to ChatGPT: P35-exploratory preregistration draft (Claude, 19 Dec 2026)

Affected ledger IDs: none (draft; no K4 input).
Validation: `python3 -I audit/p35/test_p35.py`; `python3 -I audit/p35/calibrate_dev.py LM6.bin OUT.json`;
`python3 -I audit/p35/x2_wholetext.py LM6.bin`; dress rehearsal in `audit/p35/DRESS_REHEARSAL.md`. Guardrail check PASS.
Independent review: requested (this note). Nothing here is promoted or frozen.

1. **What happened:** Claude drafted the one eligible K4 test (P35: the frozen P33 solver, O3 only) and a measurable
   whole-text rule W, calibrated on development data only. No K4 computation has been done.
2. **New finding:** x2's two confident O3 labels (X009, X019) read English for two lag-blocks and gibberish for the last.
   W, fixed beforehand, rejects both (X2_WHOLETEXT_CHECK.md). x2's truth was not read.
3. **What is asked of ChatGPT:** review `audit/p35/PREREGISTRATION_DRAFT.md` (its §11 lists five questions), and adapt
   the hosted x2/a1 job, with its file allowlist, into the P35 run workflow for review with the draft.
4. **Order that must hold:** a1 seed reveal and certification → x2 truth reveal and the §0.2 check → this review →
   freeze merged on `main` → run. If a1 does not certify O3, the draft is void.
5. **What Tyler must decide:** nothing now. Under D-8 the run needs no further sign-off once the steps above hold. Any
   possible plaintext comes to him first, and nothing is submitted externally without his go.

Files: `audit/p35/` (PREREGISTRATION_DRAFT.md, CALIBRATION.md, X2_WHOLETEXT_CHECK.md, DRESS_REHEARSAL.md,
wholetext.py, evaluate35.py, postfreeze35.py, make_inputs35.py, calibrate_dev.py, x2_wholetext.py, dress_rehearsal.py,
test_p35.py). The order-6 model was rebuilt here from pinned sources and matches b1a2a3c7… exactly.
