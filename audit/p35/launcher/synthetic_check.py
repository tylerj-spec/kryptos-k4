#!/usr/bin/env python3
"""Engineering helpers for the synthetic launcher demonstration. Development data only; never K4.

  synthetic_check.py source OUT.json
      Writes the synthetic source: rehearsal-1 challenge C0051 (revealed development O3 ciphertext, KRYPTOS alphabet,
      Vigenere, lag 24) in the draft pipeline's SYNTHETIC_ONLY_DRAFT format.
  synthetic_check.py report PRIVATE_CUSTODY.json LAUNCH_DIR LM6.bin OUT.json
      Reads the (synthetic) private custody map to find the stand-in, then reports what the P35 statistic, classifier
      and whole-text diagnostic give for it, and whether its primary equals the revealed plaintext. A real run would
      open the map only after both review phases; this demonstration does it at once because nothing is at stake.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STANDIN = "C0051"


def synthetic_source_id(custody):
    """Read the actual nested v2 custody schema, refusing a missing/ambiguous map."""
    if (custody.get("scope") != "SYNTHETIC_ONLY_DRAFT"
            or custody.get("schema") != "p35-draft-private-custody-v2"):
        raise ValueError("not a synthetic private custody v2 record")
    mapping = custody.get("mapping")
    if (not isinstance(mapping, dict) or set(mapping) != {"scope", "null_seed_hex", "mapping"}
            or mapping["scope"] != "SYNTHETIC_ONLY_DRAFT"):
        raise ValueError("private custody mapping must be the nested mapping object")
    rows = mapping["mapping"]
    if (not isinstance(rows, list) or len(rows) != 201
            or {r.get("id") for r in rows} != {f"X{i:03d}" for i in range(201)}
            or any(type(r.get("null_index")) is not int for r in rows)
            or {r["null_index"] for r in rows} != set(range(201))):
        raise ValueError("custody mapping must contain 201 unique IDs and indices")
    for row in rows:
        expected_role = "synthetic_source" if row["null_index"] == 0 else "null"
        if row.get("role") != expected_role:
            raise ValueError("custody role/index mismatch")
    return next(row["id"] for row in rows if row["null_index"] == 0)


def source(out):
    ch = json.loads((ROOT / "audit/p33/acceptance/rehearsal-1/challenges.json").read_text())
    ct = next(x["ciphertext"] for x in ch["challenges"] if x["id"] == STANDIN)
    Path(out).write_text(json.dumps({"scope": "SYNTHETIC_ONLY_DRAFT", "ciphertext": ct,
                                     "synthetic_provenance": f"P33 rehearsal-1 {STANDIN}: revealed development O3 "
                                                             "ciphertext (KA, VIG, lag 24); public; no K4"},
                                    sort_keys=True) + "\n")


def report(private, launch, lm_path, out):
    sys.path.insert(0, str(ROOT / "audit/p33"))
    sys.path.insert(0, str(ROOT / "audit/p35/claude_review_20261219"))
    import sealing as S
    import wholetext as W
    import lm33 as L
    custody = json.loads(Path(private).read_text())
    standin = synthetic_source_id(custody)
    run = Path(launch) / "run"
    feats = {r["id"]: r for r in map(json.loads, (run / "features.jsonl").read_text().splitlines()) if r}
    ans = {a["id"]: a for a in json.loads((run / "answers.json").read_text())["answers"]}
    s = {cid: r["cands"]["O3"]["lm6"] for cid, r in feats.items()}
    nulls = [v for cid, v in s.items() if cid != standin]
    ge = sum(v >= s[standin] for v in nulls)
    reh = ROOT / "audit/p33/acceptance/rehearsal-1"
    seed = S.seed_from_hex((reh / "SEED_REVEAL.txt").read_text())
    truth = {t["id"]: t for t in json.loads(S.unseal(seed, (reh / "truth.sealed").read_bytes()))["truths"]}[STANDIN]
    prim = feats[standin]["cands"]["O3"]
    lm = L.LM6(lm_path)
    w_all = {cid: W.verdict(lm, r["cands"]["O3"]["plaintext"], r["cands"]["O3"]["claim"]["lag"], -1.10,
                            float("-inf"))["pass"] for cid, r in feats.items()}
    verified = json.loads((Path(launch) / "verified.json").read_text())
    doc = {"standin_id": standin, "label": ans[standin].get("family"), "confidence": ans[standin].get("confidence"),
           "S": s[standin], "nulls_ge": ge, "n_nulls": len(nulls), "p_score": (1 + ge) / (1 + len(nulls)),
           "primary_exact": prim["plaintext"] == truth["plaintext"],
           "primary_letters_correct": sum(a == b for a, b in zip(prim["plaintext"], truth["plaintext"])),
           "primary_key_correct": {k: prim["claim"][k] == truth["params"][k] for k in ("alphabet", "mode", "lag", "primer")},
           "W_standin": w_all[standin], "W_pass_among_nulls": sum(v for cid, v in w_all.items() if cid != standin),
           "confident_O3_among_nulls": sum(1 for cid, a in ans.items()
                                           if cid != standin and a.get("family") == "O3" and a["confidence"] >= .5),
           "all_witnesses_valid": verified.get("all_witnesses_valid"), "n_primaries": verified.get("n")}
    Path(out).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps(doc))


if __name__ == "__main__":
    if sys.argv[1] == "source":
        source(sys.argv[2])
    else:
        report(*sys.argv[2:6])
