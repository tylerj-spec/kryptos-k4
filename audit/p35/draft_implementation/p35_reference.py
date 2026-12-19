"""DRAFT scalar witness/classifier reference. No imports of P33 cipher/solver code.

This verifies saved constructions, not the historical truth of a reading.
The equations and explicit ragged-sheet traversal are written separately from
the frozen P33 implementation. This draft still needs independent review.
"""
import math

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KA = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
FEATURE_NAMES = {"D1", "D2", "D3", "D4", "O3", "D1W", "D1O", "D4O"}
SIMPLER = {"D2": 0, "D1": 1, "D3": 2, "D4": 3, "O3": 4}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def letters(text, n=None):
    require(isinstance(text, str) and bool(text) and set(text) <= set(AZ), "invalid A-Z text")
    require(n is None or len(text) == n, "wrong text length")
    return text


def number(value):
    require(type(value) in (int, float) and math.isfinite(value), "nonfinite/non-numeric score")
    return value


def alpha(spec, word=None):
    if spec == "AZ":
        return AZ
    if spec == "KA":
        return KA
    require(spec == "WORD", "unregistered alphabet")
    return "".join(dict.fromkeys(letters(word) + AZ))


def scalar(p, k, alphabet, mode, decrypt=False):
    x, y = alphabet.index(p), alphabet.index(k)
    require(mode in {"VIG", "VARB", "BEAU"}, "unregistered mode")
    if mode == "VIG":
        z = x - y if decrypt else x + y
    elif mode == "VARB":
        z = x + y if decrypt else x - y
    else:
        z = y - x
    return alphabet[z % 26]


def route_indices(n, widths, clockwise):
    require(type(clockwise) is bool, "clockwise must be boolean")
    require(isinstance(widths, list) and 1 <= len(widths) <= 2, "invalid route widths")
    out = list(range(n))
    for width in widths:
        require(type(width) is int and 4 <= width <= 24, "width outside frozen scope")
        rows = [out[i:i + width] for i in range(0, n, width)]
        columns = range(width) if clockwise else reversed(range(width))
        row_order = list(reversed(rows)) if clockwise else rows
        out = [row[c] for c in columns for row in row_order if c < len(row)]
    require(sorted(out) == list(range(n)), "route is not a permutation")
    return out


def forward_witness(candidate, ciphertext=None):
    """Return the predicted 97 letters and explicit position witnesses.

    Strictly validate the fields the frozen runner actually emits. Unknown
    modifications such as resets, slips or a separate plaintext alphabet fail.
    """
    family = candidate.get("family")
    require(family in {"D1", "D2", "D3", "D4", "O3"}, "unknown family")
    plain = letters(candidate.get("plaintext"), 97)
    claim = candidate.get("claim")
    require(isinstance(claim, dict) and claim.get("family") == family, "missing/mismatched claim")
    allowed = {"family"}
    if family == "D2":
        allowed |= {"widths", "clockwise"}
    else:
        allowed |= {"alphabet", "mode"}
        if family == "O3":
            allowed |= {"lag", "primer"}
        else:
            allowed |= {"keyword"}
        if family == "D1":
            allowed |= {"alphabet_word", "omit_index", "plaintext_full"}
        if family == "D3":
            allowed |= {"widths", "clockwise"}
        if family == "D4":
            allowed |= {"route_widths", "route_clockwise", "omit_index", "plaintext_full"}
    require(set(claim) <= allowed, "unregistered claim field")
    omission = claim.get("omit_index")
    require(("omit_index" in claim) == ("plaintext_full" in claim), "incomplete omission witness")
    full = plain
    if "omit_index" in claim:
        require(family in {"D1", "D4"} and type(omission) is int and 1 <= omission <= 96,
                "omission outside frozen scope")
        full = letters(claim["plaintext_full"], 98)
        require(full[:omission] + full[omission + 1:] == plain, "omission plaintext misalignment")
    n = len(full)
    p_indices = list(range(n))
    if family in {"D2", "D3"}:
        require(len(claim.get("widths", [])) == 2, "two-turn family requires two widths")
        p_indices = route_indices(n, claim["widths"], claim["clockwise"])
    message = "".join(full[i] for i in p_indices)
    rows, encoded = [], []
    if family != "D2":
        alphabet = alpha(claim.get("alphabet"), claim.get("alphabet_word"))
        require(("alphabet_word" in claim) == (claim.get("alphabet") == "WORD"),
                "incomplete or extraneous word-alphabet claim")
        if family != "D1":
            require(claim.get("alphabet") in {"AZ", "KA"}, "alphabet outside family scope")
        if family == "O3":
            lag = claim.get("lag")
            require(type(lag) is int and 24 <= lag <= 33, "lag outside frozen scope")
            primer = letters(claim.get("primer"), lag)
            keys = primer + message[:-lag]
            key_indices = list(range(lag)) + list(range(n - lag))
        else:
            keyword = letters(claim.get("keyword"))
            lo, hi = (2, 15) if family == "D1" else (4, 12)
            require(lo <= len(keyword) <= hi, "keyword length outside frozen scope")
            if "period" in candidate:
                require(candidate["period"] == len(keyword), "period/key mismatch")
            schedule = (route_indices(n, claim["route_widths"], claim["route_clockwise"])
                        if family == "D4" else list(range(n)))
            key_indices = [i % len(keyword) for i in schedule]
            keys = "".join(keyword[i] for i in key_indices)
    for i, p in enumerate(message):
        row = {"full_cipher_index": i, "plaintext_index": p_indices[i], "plaintext_letter": p}
        if family == "D2":
            c = p
        else:
            k = keys[i]
            c = scalar(p, k, alphabet, claim.get("mode"))
            row.update(key_letter=k, key_index=key_indices[i], plaintext_rank=alphabet.index(p),
                       key_rank=alphabet.index(k), ciphertext_rank=alphabet.index(c),
                       key_source=("primer" if i < lag else "plaintext") if family == "O3" else "keyword")
        row["predicted"] = c
        if i != omission:
            row["cipher_index"] = len(encoded)
            encoded.append(c)
            rows.append(row)
    generated = "".join(encoded)
    require(len(generated) == len(rows) == 97, "not a complete witness")
    if ciphertext is not None:
        letters(ciphertext, 97)
        for row, expected in zip(rows, ciphertext):
            row.update(observed=expected, equal=row["predicted"] == expected)
        require(generated == ciphertext, "97-position forward witness failed")
    return generated, rows


def o3_decrypt(ciphertext, claim):
    """Synthetic/reference helper, never a key search."""
    letters(ciphertext, 97)
    a = alpha(claim.get("alphabet"))
    lag = claim.get("lag")
    require(type(lag) is int and 24 <= lag <= 33, "invalid lag")
    primer = letters(claim.get("primer"), lag)
    result = ""
    for i, c in enumerate(ciphertext):
        k = primer[i] if i < lag else result[i - lag]
        result += scalar(c, k, a, claim["mode"], decrypt=True)
    return result


def classifier_reference(row, cal):
    """Scalar reproduction of answer_one, for saved full frozen-run features.

    No classifier fitting and no imports of P33 or its language model. The
    adopted caller must pin CAL.json. Returned rounding follows frozen v2.
    """
    cands = dict(row["cands"])
    require(set(cands) == FEATURE_NAMES, "incomplete/changed frozen feature menu")
    for c in cands.values():
        number(c.get("score"))
    number(cands["O3"].get("lm6"))
    if cands["D1W"]["score"] > cands["D1"]["score"]:
        cands["D1"] = cands["D1W"]
    del cands["D1W"]
    for base, om in (("D1", "D1O"), ("D4", "D4O")):
        if cands[om]["score"] - cal["omit_penalty"][base] > cands[base]["score"]:
            cands[base] = dict(cands[om], omission=True)
        del cands[om]
    if cands["O3"]["claim"]["lag"] > cal["o3_max_lag_fraction"] * len(cands["O3"]["plaintext"]):
        del cands["O3"]
    for simple, general in cal["nested"]:
        if simple in cands and general in cands and cands[general]["score"] - cands[simple]["score"] <= cal["nest_eps"]:
            del cands[general]
    zs = {}
    for family, c in cands.items():
        value = c[cal["feature"].get(family, "score")]
        z = []
        for table in (cal["null"], cal["null_shuffled"]):
            st = table.get(family)
            if st:
                require(number(st["sd"]) > 0, "invalid calibration spread")
                z.append((value - number(st["mean"])) / st["sd"])
        if z:
            zs[family] = min(z)
    if not zs:
        return {"id": row["id"], "family": "ABSTAIN", "confidence": 0.0}
    order = sorted(zs, key=lambda f: (-zs[f], SIMPLER[f]))
    result = {"id": row["id"], "ranking": order[:3], "z": {f: round(v, 3) for f, v in zs.items()}}
    best = order[0]
    zb = zs[best]
    if zb < cal["z_min"]:
        return dict(result, family="ABSTAIN", confidence=0.0)
    z2 = zs[order[1]] if len(order) > 1 else -1e9
    margin = min(1.0, max(0.0, (zb - z2) / cal["margin"]))
    confidence = .5 * (1 + math.erf(((zb - cal["z_min"]) / 2) / math.sqrt(2))) * margin
    c = cands[best]
    return dict(result, family=best, confidence=round(confidence, 4), plaintext=c["plaintext"], claim=c["claim"])
