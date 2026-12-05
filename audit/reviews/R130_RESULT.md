# R130: L218, US Army M-94 cylinder with its documented disks, exact crib check: GATE NO-GO (G4 arm B 239/240 under the registered rule; a gap in the rule, not the checker); K4 not run

Affected ledger IDs: L218 (new)

Validation:
- **Order of commits:**
  - pre-registration 3a7f80e, pushed alone, with the disks and source data pinned;
  - source f14afe5;
  - gate run and freeze ea0de98.

  No K4 file was read.
- **Resources.** The gate job was COMPLETE under `audit/run_bounded_agg.py`: 128 s wall, 127 s CPU, 18 MB, against
  1,800 s, 3,600 s and 2,048 MiB.
- **Diagnosis.**
  - `r130/audit/replay_miss130.py` replays the gate's seed and reproduces exactly the one miss.
  - Both implementations agree on it.
  - The true vector matches perfectly with the corrupted letter dropped.
  - An exact survivor equal to the truth on every other line exists.
- **CI.** `r130-m94.yml`:
  - checks the protocol, source and gate hashes;
  - re-runs the manual examples;
  - re-runs the replay and requires exactly that one miss, with the implementations agreeing.
- **Guardrail check:** PASS.

Independent review: NONE. One model (Claude Code) built and ran it. New audit group C7.

## Plaintext scorecard
1. **K4 agreement:** no plaintext. The confirmed position is unchanged: 5/24, inconclusive, no verified plaintext.
2. **Capability:** not a solver round.
3. **Coverage:** none. The M-94 disks are sourced and pinned for any later round.

## Points for the reviewer
1. **Stop conditions 1 and 2.** A planted control was scored as missed, and the remedy is a criterion change after the
   gate ran. Amendment 1 (`r130/audit/AMENDMENT_1_PROPOSED.md`) is proposed and not in force. It needs Tyler's
   decision.
2. **The disk sourcing can be checked on its own** (`r130/data/SOURCES.md`). Two transcriptions and two primary-source
   worked examples were used. The pinned set fits all 202 example pairs.
3. **Erratum 1** corrects the pre-registration's count of lines in arm B. No count changes.
