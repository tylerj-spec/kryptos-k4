"""Literal, standard-library-only R106 V2 recount mechanics.

No solver, kernel, reference, evaluator or V1 recount is imported. Some generic
validation and literal equations are carried forward from this auditor's V1
source. Only saved states and the 10,000 immediate outer B states are rebuilt;
transient conditional/joint search states are never generated.
"""
from array import array
import hashlib
import json
import math
from pathlib import PurePosixPath
import re
import struct
import sys

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
PREFIX = b"R106-P2-DEV-v2"
MODEL_SHA = "d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43"
STATE_FIELDS = ("A", "B", "b", "c", "starts", "primer", "ranks", "plaintext",
                "integer_score", "L", "s1", "s2")
META_FIELDS = ("case", "arm", "start", "event", "event_sequence", "state_id",
               "global_proposal", "block", "local_proposal", "source_state_id")
ARMS = ("primary", "diagnostic")
ORDER = (("primary", 0), ("diagnostic", 0), ("primary", 1), ("diagnostic", 1))
PER_START = {"primary": [192000, 200, 12000, 12000],
             "diagnostic": [172960, 21620, 10810, 10810]}
CASE_TYPES = [729920, 43640, 45620, 45620]


class AuditFailure(ValueError):
    pass


class Incomplete(AuditFailure):
    pass


def need(condition, message):
    if not condition:
        raise AuditFailure(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def same(actual, expected, label):
    # JSON comparison preserves True/1 and integer/float distinctions.
    need(canonical(actual) == canonical(expected), label + " differs")


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def number(token):
        value = float(token)
        need(math.isfinite(value), "nonfinite JSON number")
        return value
    def invalid(_):
        raise AuditFailure("nonfinite JSON constant")
    return json.loads(raw, object_pairs_hook=pairs, parse_float=number, parse_constant=invalid)


def keys(value, expected, label):
    need(type(value) is dict and set(value) == set(expected), label + " fields differ")


def integer(value, lo, hi, label):
    need(type(value) is int and lo <= value <= hi, label + " is outside its integer range")
    return value


def metric(value, lo, hi, label):
    need(type(value) in (int, float) and math.isfinite(value) and lo <= value <= hi,
         label + " is invalid")
    return value


def path_ok(value):
    need(type(value) is str and value and not any(c in value for c in ("\\", ":", "\n", "\r", "\0")),
         "unsafe Git path")
    path = PurePosixPath(value)
    need(not path.is_absolute() and str(path) == value and not {".", ".."} & set(path.parts),
         "noncanonical Git path")
    return value


def manifest(raw, expected=None):
    result = {}
    for line in raw.decode("ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})[ \t]+(\S+)", line)
        need(match is not None, "malformed manifest line")
        digest, path = match.groups()
        path_ok(path)
        need(path not in result, "duplicate manifest path")
        result[path] = digest
    need(result and (expected is None or set(result) == set(expected)), "manifest path set differs")
    return result


def alphabet(value):
    need(type(value) is str and len(value) == 26 and set(value) == set(AZ),
         "invalid alphabet permutation")
    return {letter: rank for rank, letter in enumerate(value)}


def letters(value):
    need(type(value) is str and len(value) == 97 and set(value) <= set(AZ), "expected 97 A-Z letters")
    return value


def vector(value, length, label):
    need(type(value) is list and len(value) == length, label + " length differs")
    for item in value:
        integer(item, 0, 25, label)


def parameters(lag, s1, s2, constant):
    integer(lag, 1, 5, "lag")
    need(type(s1) is type(s2) is int and s1 in (-1, 1) and s2 in (-1, 1), "invalid signs")
    integer(constant, 0, 25, "constant")


def encrypt(plaintext, A, B, lag, s1, s2, constant, primer, resets=None):
    a = alphabet(A)
    alphabet(B)
    letters(plaintext)
    parameters(lag, s1, s2, constant)
    vector(primer, lag, "primer")
    result = []
    for position, letter in enumerate(plaintext):
        if position < lag:
            additive = primer[position]
        elif resets is not None and position in resets:
            additive = resets[position]
        else:
            additive = s2 * a[plaintext[position - lag]] + constant
        result.append(B[(s1 * a[letter] + additive) % 26])
    return "".join(result)


def decrypt(ciphertext, A, B, lag, s1, s2, constant, primer, resets=None):
    alphabet(A)
    b = alphabet(B)
    letters(ciphertext)
    parameters(lag, s1, s2, constant)
    vector(primer, lag, "primer")
    ranks = []
    for position, letter in enumerate(ciphertext):
        if position < lag:
            additive = primer[position]
        elif resets is not None and position in resets:
            additive = resets[position]
        else:
            additive = s2 * ranks[position - lag] + constant
        ranks.append(s1 * (b[letter] - additive) % 26)
    return "".join(A[rank] for rank in ranks), ranks


def load_scores(raw, expected_sha=MODEL_SHA):
    need(len(raw) == 4 * 26**4 and sha(raw) == expected_sha, "quadgram model size/hash differs")
    need(sys.float_info.radix == 2 and sys.float_info.mant_dig == 53, "binary64 Python floats required")
    result = array("q")
    need(result.itemsize == 8, "signed 64-bit score storage required")
    largest = 0
    for (value,) in struct.iter_unpack("<f", raw):
        need(math.isfinite(value), "nonfinite float32 model entry")
        # A binary32 value is exact in binary64. Multiplication by 10000 needs
        # at most 34 significant bits; Python round then implements ties-even.
        converted = round(value * 10000)
        integer(converted, -(2**63), 2**63 - 1, "quantized model entry")
        result.append(converted)
        largest = max(largest, abs(converted))
    need(94 * largest <= 2**63 - 1, "model permits signed-64 quadgram-sum overflow")
    return result


def score(plaintext, table):
    letters(plaintext)
    nums = [ord(letter) - 65 for letter in plaintext]
    total = 0
    for i in range(94):
        index = ((nums[i] * 26 + nums[i + 1]) * 26 + nums[i + 2]) * 26 + nums[i + 3]
        total += table[index]
    return total


def state_from_key(challenge, A, B, constant, starts, table):
    """Literal reconstruction for paired initial and immediate B states only."""
    alphabet(A)
    b = alphabet(B)
    ciphertext = letters(challenge["ciphertext"])
    lag, s1, s2 = challenge["L"], challenge["s1"], challenge["s2"]
    parameters(lag, s1, s2, constant)
    vector(starts, lag, "chain starts")
    ranks = []
    for position, letter in enumerate(ciphertext):
        if position < lag:
            rank = starts[position]
        else:
            rank = s1 * (b[letter] - s2 * ranks[position - lag] - constant) % 26
        ranks.append(rank)
    plaintext = "".join(A[rank] for rank in ranks)
    primer = [(b[ciphertext[i]] - s1 * ranks[i]) % 26 for i in range(lag)]
    return {"A": A, "B": B, "b": [b[ch] for ch in AZ], "c": constant,
            "starts": list(starts), "primer": primer, "ranks": ranks,
            "plaintext": plaintext, "integer_score": score(plaintext, table),
            "L": lag, "s1": s1, "s2": s2}


def state_fields(state):
    return {field: state[field] for field in STATE_FIELDS}


def witness(state, challenge, table):
    for field in ("L", "s1", "s2"):
        same(state[field], challenge[field], "state " + field)
    a, b = alphabet(state["A"]), alphabet(state["B"])
    letters(state["plaintext"])
    vector(state["starts"], state["L"], "chain starts")
    vector(state["ranks"], 97, "saved ranks")
    vector(state["b"], 26, "inverse alphabet")
    integer(state["integer_score"], -(2**63), 2**63 - 1, "integer score")
    forward = encrypt(state["plaintext"], state["A"], state["B"], state["L"], state["s1"],
                      state["s2"], state["c"], state["primer"])
    need(forward == letters(challenge["ciphertext"]), "full forward ciphertext differs")
    plaintext, ranks = decrypt(challenge["ciphertext"], state["A"], state["B"], state["L"],
                               state["s1"], state["s2"], state["c"], state["primer"])
    same(plaintext, state["plaintext"], "full inverse plaintext")
    same(ranks, state["ranks"], "all 97 ranks")
    same(ranks[:state["L"]], state["starts"], "chain starts")
    same([b[ch] for ch in AZ], state["b"], "inverse-B entries")
    expected_primer = [(b[challenge["ciphertext"][i]] - state["s1"] * a[state["plaintext"][i]]) % 26
                      for i in range(state["L"])]
    same(expected_primer, state["primer"], "derived primer")
    same(score(state["plaintext"], table), state["integer_score"], "literal integer score")


def immediate_b_state(pre, u, v, challenge, table):
    integer(u, 0, 25, "outer B u")
    integer(v, 0, 25, "outer B v")
    need(u != v, "outer B swap repeats its entry")
    ranks_by_letter = alphabet(pre["B"])
    inverse = [ranks_by_letter[ch] for ch in AZ]
    inverse[u], inverse[v] = inverse[v], inverse[u]
    B = [None] * 26
    for letter, rank in zip(AZ, inverse):
        B[rank] = letter
    return state_from_key(challenge, pre["A"], "".join(B), pre["c"], pre["starts"], table)


def match_count(left, right):
    letters(left)
    letters(right)
    return sum(a == b for a, b in zip(left, right))


def accepted(old_score, new_score, word, temperature):
    integer(old_score, -(2**63), 2**63 - 1, "old acceptance score")
    integer(new_score, -(2**63), 2**63 - 1, "new acceptance score")
    integer(word, 0, 2**32 - 1, "acceptance word")
    metric(temperature, 0.05, 30.0, "temperature")
    return new_score >= old_score or math.log((word + 0.5) / 2**32) < (
        new_score - old_score) / (10000 * temperature)


def outer_temperature(start, block):
    integer(start, 0, 1, "outer start")
    integer(block, 0, 199, "outer block")
    return 0.05 + ((3.5, 30.0)[start] - 0.05) * (1 - block / 199)


class Stream:
    """Indexed SHA counter; no author stream code or generated random file."""
    def __init__(self, domain):
        need(type(domain) is str and domain and domain.isascii() and "\0" not in domain, "invalid stream domain")
        self.domain = domain
        self.prefix = PREFIX + b"\0" + domain.encode("ascii") + b"\0"
        self.used = 0
        self.cached_block = -1
        self.values = ()

    def word(self):
        block, slot = divmod(self.used, 8)
        if block != self.cached_block:
            digest = hashlib.sha256(self.prefix + struct.pack(">Q", block)).digest()
            self.values = struct.unpack(">8I", digest)
            self.cached_block = block
        self.used += 1
        return self.values[slot]

    def below(self, modulus):
        integer(modulus, 1, 2**32, "stream modulus")
        ceiling = (2**32 // modulus) * modulus
        while True:
            value = self.word()
            if value < ceiling:
                return value % modulus

    def shuffled(self, values):
        values = list(values)
        for end in range(len(values) - 1, 0, -1):
            pick = self.below(end + 1)
            values[pick], values[end] = values[end], values[pick]
        return values

    def advance(self, count):
        """Only fixed, branch-independent acceptance counts can skip hashing."""
        integer(count, 0, 216200, "fixed acceptance word count")
        self.used += count

    def record(self):
        return {"domain": self.domain, "words_consumed": self.used,
                "blocks_generated": (self.used + 7) // 8,
                "buffer_position": (self.used - 1) % 8 + 1 if self.used else 0}


def consume_moves(stream, lag, count, cycle):
    """Recount rejection draws, without constructing any proposed state."""
    integer(lag, 1, 5, "draw lag")
    need(cycle in (18, 20) and count % cycle == 0, "draw cycle/count differs")
    moduli = [26, 25] * (16 if cycle == 18 else 18) + [25, lag, 25]
    for _ in range(count // cycle):
        for modulus in moduli:
            stream.below(modulus)


def reproduce_streams(ident, lag):
    need(type(ident) is str and re.fullmatch(r"D\d{3}", ident), "invalid case ID")
    integer(lag, 1, 5, "lag")
    records, initials, blocks = {}, {}, {}
    def save(stream):
        need(stream.domain not in records, "duplicate expected stream")
        records[stream.domain] = stream.record()
    for start in range(2):
        initial = Stream(f"solve/{ident}/paired-start/{start}")
        A, B = "".join(initial.shuffled(AZ)), "".join(initial.shuffled(AZ))
        constant = initial.below(26)
        starts = [initial.below(26) for _ in range(lag)]
        initials[start] = (A, B, constant, starts)
        save(initial)
        base = f"nested/{ident}/start/{start}"
        proposals, accept = Stream(base + "/initial-proposals"), Stream(base + "/initial-accept")
        consume_moves(proposals, lag, 18000, 18)
        accept.advance(18000)
        save(proposals)
        save(accept)
        outer, outer_accept = Stream(base + "/outer-proposals"), Stream(base + "/outer-accept")
        for block in range(200):
            u, w = outer.below(26), outer.below(25)
            v = w if w < u else w + 1
            proposals = Stream(base + f"/block/{block}/proposals")
            accept = Stream(base + f"/block/{block}/accept")
            consume_moves(proposals, lag, 990, 18)
            accept.advance(990)
            word = outer_accept.word()
            blocks[start, block] = {"u": u, "v": v, "word": word,
                                    "proposal": proposals.record(), "acceptance": accept.record(),
                                    "outer_proposal": outer.record(), "outer_acceptance": outer_accept.record()}
            save(proposals)
            save(accept)
        save(outer)
        save(outer_accept)
        base = f"joint/{ident}/start/{start}"
        proposals, accept = Stream(base + "/proposals"), Stream(base + "/accept")
        consume_moves(proposals, lag, 216200, 20)
        accept.advance(216200)
        save(proposals)
        save(accept)
    need(len(records) == 814, "independent stream inventory differs")
    return {"records": records, "initials": initials, "blocks": blocks}


def nomination(bests):
    need(type(bests) is list and len(bests) == 2, "two arm-specific start bests required")
    winner = 0 if bests[0]["integer_score"] >= bests[1]["integer_score"] else 1
    agreement = match_count(bests[winner]["plaintext"], bests[1 - winner]["plaintext"])
    return {"winner_start": winner, "score_pass": bests[winner]["integer_score"] >= -4300000,
            "other_start_agreement": agreement,
            "nominated": bests[winner]["integer_score"] >= -4300000 and agreement >= 90}


def artificial_controls():
    """Analytic constant-rank witnesses and corruptions, before real data I/O."""
    class Table:
        def __getitem__(self, index):
            integer(index, 0, 26**4 - 1, "artificial quadgram index")
            return 12
    table, checked = Table(), 0
    A, B, rank, constant = AZ[7:] + AZ[:7], AZ[::-1], 3, 17
    for lag in range(1, 6):
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                primer = list(range(lag))
                ciphertext = "".join(B[(s1 * rank + k) % 26] for k in primer)
                ciphertext += B[(s1 * rank + s2 * rank + constant) % 26] * (97 - lag)
                challenge = {"id": "ARTIFICIAL", "ciphertext": ciphertext, "L": lag, "s1": s1, "s2": s2}
                state = state_from_key(challenge, A, B, constant, [rank] * lag, table)
                same(state["plaintext"], A[rank] * 97, "analytic constant plaintext")
                same(state["primer"], primer, "analytic primer")
                same(state["integer_score"], 94 * 12, "analytic scalar score")
                witness(state, challenge, table)
                checked += 1
    rejected = 0
    for kind in range(7):
        bad = parse(canonical(state))
        if kind == 0:
            bad["primer"][0] = (bad["primer"][0] + 1) % 26
        elif kind == 1:
            bad["plaintext"] = bad["plaintext"][:-1] + ("A" if bad["plaintext"][-1] != "A" else "B")
        elif kind == 2:
            bad["integer_score"] += 1
        elif kind == 3:
            bad["starts"][0] = (bad["starts"][0] + 1) % 26
        elif kind == 4:
            bad["b"][0], bad["b"][1] = bad["b"][1], bad["b"][0]
        elif kind == 5:
            bad["ranks"][5] = (bad["ranks"][5] + 1) % 26
        else:
            bad["A"] = "A" * 26
        try:
            witness(bad, challenge, table)
        except AuditFailure:
            rejected += 1
        else:
            raise AuditFailure("corrupt artificial witness accepted")
    return {"status": "PASS", "analytic_lag_sign_witnesses": checked,
            "corrupt_witnesses_rejected": rejected, "registered_data_reads": 0, "solver_calls": 0}
