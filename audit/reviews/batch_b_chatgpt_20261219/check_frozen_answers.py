#!/usr/bin/env python3
"""Answer-only scalar verification; does not open or score against panel truth."""
import hashlib
import json
from pathlib import Path


def main():
    base = Path(__file__).resolve().parent
    input_bytes = (base / "inputs.json").read_bytes()
    answer_bytes = (base / "panel_run/answers.json").read_bytes()
    inputs = json.loads(input_bytes)["cases"]
    envelope = json.loads(answer_bytes)
    answers = envelope["answers"]
    assert hashlib.sha256(input_bytes).hexdigest() == "7b289a1e52f54d765c596c74323a985f3b1534013b8268c55b0f7bf304347921"
    assert hashlib.sha256(answer_bytes).hexdigest() == "ca9f17dfcbb9a284a31d617f2f4c06c59121935f5601c34ccba08e1d4594114d"
    assert envelope["inputs_sha256"] == hashlib.sha256(input_bytes).hexdigest()
    assert envelope["source_sha256"] == "ba31ac473b072280c198b326690fb242591aed25681a673f676dad77a13368c0"
    assert envelope["model_sha256"] == "d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43"
    by_id = {a["id"]: a for a in answers}
    assert len(inputs) == len(answers) == len(by_id) == 80
    assert {c["id"] for c in inputs} == set(by_id)
    failures = []
    alphabet = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    for case in inputs:
        a = by_id[case["id"]]
        aa, bb, p = a["A"], case["B"], a["plaintext"]
        lag, s1, s2 = case["L"], case["s1"], case["s2"]
        assert len(aa) == len(bb) == 26 and set(aa) == set(bb) == alphabet
        assert len(p) == len(case["ciphertext"]) == 97 and set(p) <= alphabet
        assert lag in range(1, 6) and s1 in (-1, 1) and s2 in (-1, 1)
        assert len(a["primer"]) == lag and all(type(x) is int for x in a["primer"])
        ar = {letter: rank for rank, letter in enumerate(aa)}
        br = {letter: rank for rank, letter in enumerate(bb)}
        encrypted = []
        decoded_ranks = []
        for i in range(97):
            shift = a["primer"][i] if i < lag else s2 * ar[p[i-lag]] + a["c"]
            encrypted.append(bb[(s1 * ar[p[i]] + shift) % 26])
            inverse_shift = a["primer"][i] if i < lag else s2 * decoded_ranks[i-lag] + a["c"]
            decoded_ranks.append((s1 * (br[case["ciphertext"][i]] - inverse_shift)) % 26)
        if "".join(encrypted) != case["ciphertext"] or "".join(aa[x] for x in decoded_ranks) != p:
            failures.append(case["id"])
    result = {
        "scope": "Root answer-only scalar verification; no truth or accuracy accessed",
        "answers_sha256": hashlib.sha256(answer_bytes).hexdigest(),
        "inputs_sha256": hashlib.sha256(input_bytes).hexdigest(),
        "unique_outputs": len(answers),
        "full_97_forward_and_inverse_witnesses": len(answers) - len(failures),
        "failures": failures,
    }
    assert not failures
    (base / "panel_run/ROOT_ANSWER_PREFLIGHT.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
