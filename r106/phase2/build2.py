#!/usr/bin/env python3
"""Generate the registered, public development set; never run a search."""
import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import protocol2 as p
sys.path.insert(0, str(p.PHASE1))
import reference106 as ref

SIGNS = ((1, -1), (1, 1), (-1, 1), (-1, -1))


def normalize(text):
    letters = []
    for ch in text:
        if "a" <= ch <= "z":
            ch = chr(ord(ch) - 32)
        if ch in p.AZ:
            letters.append(ch)
    p.need(len(letters) >= 97, "public paragraph too short")
    return "".join(letters[:97])


def key(rng, L):
    return {"A": rng.alphabet(), "B": rng.alphabet(), "c": rng.randbelow(26),
            "primer": [rng.randbelow(26) for _ in range(L)]}


def encrypt(row):
    return ref.encrypt(row["plaintext"], row["A"], row["B"], row["L"],
                       row["s1"], row["s2"], row["c"], row["primer"])


def reset_encrypt(row):
    pt, A, B = row["plaintext"], row["A"], row["B"]
    L, s1, s2, c = row["L"], row["s1"], row["s2"], row["c"]
    ranks = [A.index(ch) for ch in pt]
    out = []
    for i, x in enumerate(ranks):
        if i < L:
            term = row["primer"][i]
        elif 48 <= i < 48 + L:
            term = row["reset_primer"][i - 48]
        else:
            term = s2 * ranks[i - L] + c
        out.append(B[(s1 * x + term) % 26])
    return "".join(out)


def reset_decrypt(row):
    A, B, L = row["A"], row["B"], row["L"]
    ranks = []
    for i, ch in enumerate(row["ciphertext"]):
        if i < L:
            term = row["primer"][i]
        elif 48 <= i < 48 + L:
            term = row["reset_primer"][i - 48]
        else:
            term = row["s2"] * ranks[i - L] + row["c"]
        ranks.append((row["s1"] * (B.index(ch) - term)) % 26)
    return "".join(A[x] for x in ranks)


def generate():
    p.need(p.digest(HERE / "PREREGISTRATION.md") == p.REGISTRATION_SHA256, "registered protocol changed")
    p.need(p.digest(HERE / "PUBLIC_TEXTS.md") == p.TEXTS_SHA256, "registered public prose changed")
    p.check_dependency_bytes()
    old = p.PHASE1 / "public_fixtures.json"
    p.need(p.digest(old) == p.PHASE1_FIXTURES_SHA256, "phase-1 public fixture bytes differ")
    phase1 = json.loads(old.read_bytes())["profile"]
    p.need(len(phase1) == 10, "phase-1 profile text count differs")
    block = re.search(r"```json\n(.*?)\n```", (HERE / "PUBLIC_TEXTS.md").read_text(), re.S)
    p.need(block is not None, "public text block missing")
    prose = json.loads(block.group(1))
    p.need(type(prose) is list and len(prose) == 10 and all(type(t) is str for t in prose), "public text schema")
    rows = []
    for j, old_row in enumerate(phase1):
        L, (s1, s2) = j // 2 + 1, SIGNS[j % 4]
        rng = p.CounterStream(f"positive/{j:02d}/key")
        row = {"name": f"P{j:02d}", "class": "positive", "L": L, "s1": s1, "s2": s2,
               "plaintext": old_row["plaintext"], **key(rng, L)}
        row["ciphertext"] = encrypt(row)
        row["streams"] = [rng.record()]
        rows.append(row)
    # Fixed reading of registration: for each L, append its uniform then shuffled case.
    for L in range(1, 6):
        rng = p.CounterStream(f"uniform/{L}/text")
        s1, s2 = (1, -1) if L % 2 else (-1, 1)
        ct = "".join(p.AZ[rng.randbelow(26)] for _ in range(97))
        rows.append({"name": f"U_{L}", "class": "uniform", "L": L, "s1": s1, "s2": s2,
                     "ciphertext": ct, "plaintext": None, "streams": [rng.record()]})
        rng = p.CounterStream(f"shuffle/{L}/key")
        s1, s2 = (1, 1) if L % 2 else (-1, -1)
        row = {"name": f"S_{L}", "class": "shuffled", "L": L, "s1": s1, "s2": s2,
               "plaintext": None, "base_plaintext": normalize(prose[L - 1]), **key(rng, L)}
        row["unshuffled_ciphertext"] = encrypt({**row, "plaintext": row["base_plaintext"]})
        route_rng = p.CounterStream(f"shuffle/{L}/route")
        route = route_rng.shuffle(list(range(97)))
        row["route"] = route
        row["ciphertext"] = "".join(row["unshuffled_ciphertext"][i] for i in route)
        row["streams"] = [rng.record(), route_rng.record()]
        rows.append(row)
    for L in range(1, 6):
        rng = p.CounterStream(f"reset/{L}/key")
        s1, s2 = SIGNS[(L - 1) % 4]
        row = {"name": f"R_{L}", "class": "reset_rival", "L": L, "s1": s1, "s2": s2,
               "plaintext": normalize(prose[L + 4]), "cut": 48, **key(rng, L)}
        row["reset_deltas"] = [1 + rng.randbelow(25) for _ in range(L)]
        row["reset_primer"] = [(s2 * row["A"].index(row["plaintext"][48 + j - L]) + row["c"] + d) % 26
                               for j, d in enumerate(row["reset_deltas"])]
        row["ciphertext"] = reset_encrypt(row)
        p.need(reset_decrypt(row) == row["plaintext"], "public reset construction does not invert")
        p.need(row["ciphertext"] != encrypt(row), "reset construction did not change ordinary ciphertext")
        row["streams"] = [rng.record()]
        rows.append(row)
    order_rng = p.CounterStream("case-order")
    order_rng.shuffle(rows)
    cases = []
    for j, row in enumerate(rows):
        row["id"] = f"D{j:03d}"
        cases.append({k: row[k] for k in ("id", "ciphertext", "L", "s1", "s2")})
        cases[-1]["streams"] = [p.domains(row["id"], start) for start in range(4)]
    challenge = {"schema": "r106-phase2-challenges-v1", "cases": cases}
    p.validate_challenges(challenge)
    truth = {"schema": "r106-phase2-public-truth-v1", "scope": "EXPOSED_DEVELOPMENT_ONLY",
             "seed_prefix": p.PREFIX.decode(), "order_stream": order_rng.record(),
             "phase1_text_source_commit": p.PHASE1_COMMIT,
             "phase1_text_file_sha256": p.PHASE1_FIXTURES_SHA256,
             "registration_commit": p.REGISTRATION_COMMIT, "public_texts_sha256": p.TEXTS_SHA256,
             "unshuffled_generation_order": "P00..P09,U_1,S_1,..,U_5,S_5,R_1..R_5", "cases": rows}
    return challenge, truth


def prepare():
    challenge, truth = generate()
    items = {HERE / "inputs/challenges.json": p.json_bytes(challenge),
             HERE / "public_truth/TRUTH.json": p.json_bytes(truth)}
    for path, raw in items.items():
        if path.exists():
            p.need(path.read_bytes() == raw, "refusing to replace different prepared public bytes")
        else:
            p.write_once(path, raw)
    receipt = {"schema": "r106-phase2-public-preparation-v1", "registration_commit": p.REGISTRATION_COMMIT,
               "challenge_sha256": p.sha(items[HERE / "inputs/challenges.json"]),
               "truth_sha256": p.sha(items[HERE / "public_truth/TRUTH.json"]),
               "counts": {"positive": 10, "uniform": 5, "shuffled": 5, "reset_rival": 5},
               "optimizer_calls": 0, "S105_calls": 0, "scope": "PUBLIC_GENERATION_ONLY_NO_SELECTION"}
    dest = HERE / "PREPARATION_RECEIPT.json"
    if dest.exists():
        p.need(dest.read_bytes() == p.json_bytes(receipt), "prepared receipt changed")
    else:
        p.write_once(dest, p.json_bytes(receipt))
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prepare", action="store_true", required=True)
    ap.parse_args()
    prepare()
