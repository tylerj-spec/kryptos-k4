# Claude's P35 review instruments (19 Dec 2026)

Review evidence behind `audit/reviews/P35_CLAUDE_REVIEW_20261219.md`. Development data only; no K4 input. The adopted
P35 draft is ChatGPT's `audit/p35/DRAFT_PREREGISTRATION_20261219.md`. `PREREGISTRATION_DRAFT.md` here is withdrawn and
kept only as a record.

| File | What it is |
|---|---|
| `wholetext.py`, `CALIBRATION.md`, `calibrate_dev.py` | Whole-text block diagnostic W, calibrated on development data (amendment A1) |
| `X2_WHOLETEXT_CHECK.md`, `x2_wholetext.py` | W applied to x2's two confident O3 answers before the truth reveal; both fail |
| `crosscheck_chatgpt.py`, `CROSSCHECK_RESULT.json` | Independent checks of ChatGPT's cipher and classifier references, and the saved-score recount |
| `evaluate35.py` | Contains the separately written O3 cipher (`forward_o3`) used by the cross-check. Its decision logic is superseded |
| `DRESS_REHEARSAL.md`, `dress_rehearsal.py`, `dress/` | The unchanged frozen solver run end to end on two public stand-ins; reproduces the saved rehearsal-1 answers |
| `make_inputs35.py`, `postfreeze35.py` | Superseded by ChatGPT's `p35_pipeline.py`; kept for the record |
| `test_p35.py` | Tests for the above |
| `EXPOSURE_LOG.md` | Charter §12 log: an unconfirmed public K4 claim reached this session after the files above were written |
