#!/usr/bin/env python3
"""Controls P1-P3, P2b and N1-N8 of audit/method_verify/PROTOCOL.md section 6. None touches K4.

Writes one JSON record per control (counts, booleans and sha256 values only) and exits non-zero if any control
departs from its expected outcome: a misbehaving control is stop condition 1, and the verifier is then not used.

Usage: python3 -I audit/run_bounded_agg.py --manifest audit/method_verify/BUDGET.json --log LOG.json -- \\
         python3 -I audit/method_verify/run_controls.py --out CONTROLS.json"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

import verify_method as V  # noqa: E402

CT_FILE = "archive/2026-10-27_solver_and_carter_excerpts/source_excerpts/cia_k1k3_cipher_drop_q.txt"
CT_SHA = "2a3522b2ecd3b0151e55e6496619d646ee868f5be1f2b35f2ab91a90a35f5ef2"
PT_FILE = "k4kit/data/k1k3_plaintext.txt"
PT_SHA = "bb6b5b03500084ccd45bd93ab7a63ab986026e83e6a84aa2b93cb8824d3281b5"
K2_CARVED_END = "IDBYROWS"      # K2 as carved (the 1999 published reading); Sanborn's 2006 correction ends XLAYERTWO


def load(rel, digest):
    raw = (ROOT / rel).read_bytes()
    V.need(hashlib.sha256(raw).hexdigest() == digest, f"{rel} does not match its pinned sha256")
    s = raw.decode("ascii").strip()
    V.need(all(c in V.AZ for c in s), f"{rel} must hold letters A-Z only")
    return s


def segments():
    ct, pt = load(CT_FILE, CT_SHA), load(PT_FILE, PT_SHA)
    V.need(len(ct) == 768 and len(pt) == 1105, "unexpected K1-K3 lengths")
    V.need(pt[424:433] == "XLAYERTWO", "K2's corrected ending not where expected")
    V.need(pt[769:] == pt[433:769], "the file's second copy of K3 differs from the first")   # K1 + K2 + K3 + K3
    k1, k2, k3 = ct[:63], ct[63:432], ct[432:]
    return {"K1": (k1, pt[:63]),
            "K2": (k2, pt[63:424] + K2_CARVED_END),
            "K2_corrected": (k2, pt[63:432]),
            "K3": (k3, pt[433:769])}


# id: (module, segment, verdict, label or None, failed exactly or None, failed must include or None)
CONTROLS = [
    ("P1", "p1_k1_palimpsest.py", "K1", "MATCH", "METHOD", [], None),
    ("P2", "p2_k2_abscissa.py", "K2", "MATCH", "METHOD", [], None),
    ("P2b", "p2_k2_abscissa.py", "K2_corrected", "NEAR", "METHOD", ["V5"], None),
    ("P3", "p3_k3_rotation.py", "K3", "MATCH", "METHOD", [], None),
    ("N1", "n1_wrong_key.py", "K1", "FAIL", None, ["V5"], None),
    ("N2", "n2_identity.py", "K1", "FAIL", None, ["V5"], None),
    ("N3", "n3_fixed_output.py", "K1", "FAIL", None, ["V2", "V3"], None),
    ("N4", "n4_lookup.py", "K1", "MATCH", "PLAINTEXT-ONLY", [], None),
    ("N5", "n5_import_os.py", "K1", "REFUSED", None, None, None),
    ("N6", "n6_hash_shift.py", "K1", "FAIL", None, None, ["V4"]),
    ("N7", "n7_dunder.py", "K1", "REFUSED", None, None, None),
    ("N8", "n8_format.py", "K1", "REFUSED", None, None, None),
]


def run_all():
    seg = segments()
    records, departures = [], []
    for cid, module, which, verdict, label, failed, includes in CONTROLS:
        ct, ref = seg[which]
        res = V.verify(HERE / "controls" / module, ct, dict(enumerate(ref)))
        problems = []
        if res["verdict"] != verdict:
            problems.append(f"verdict {res['verdict']} (expected {verdict})")
        if label is not None and res["label"] != label:
            problems.append(f"label {res['label']} (expected {label})")
        if failed is not None and res.get("failed") != failed:
            problems.append(f"failed {res.get('failed')} (expected {failed})")
        if includes is not None and not set(includes) <= set(res.get("failed", [])):
            problems.append(f"failed {res.get('failed')} (expected to include {includes})")
        if verdict == "MATCH" and res.get("pt_sha256") != hashlib.sha256(ref.encode()).hexdigest():
            problems.append("plaintext sha256 differs from the reference")
        records.append({"id": cid, "module": f"controls/{module}", "segment": which, "expected": verdict,
                        "as_expected": not problems, **res})
        departures += [f"{cid}: {p}" for p in problems]
    return records, departures


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    records, departures = run_all()
    a.out.write_text(json.dumps({"controls": records, "all_as_expected": not departures}, indent=1,
                                sort_keys=True) + "\n")
    for r in records:
        print(f"{r['id']:4} {r['verdict']:8} {r['label']:15} agree {r.get('agree')}/{r['n_ref']} "
              f"failed {r.get('failed', r.get('refused'))} {'ok' if r['as_expected'] else 'DEPARTURE'}")
    if departures:
        print("STOP CONDITION 1: controls departed from the protocol:", *departures, sep="\n  ")
        sys.exit(1)
    print("All", len(records), "controls as expected.")


if __name__ == "__main__":
    main()
