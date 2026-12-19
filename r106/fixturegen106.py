"""Public fixture preparation and specified counter streams; no optimizer."""
import hashlib
import json
import re
from pathlib import Path

import reference106 as ref

PREFIX = b"R106-P1-20261219-v1"
SIGNS = ((1, 1), (1, -1), (-1, 1), (-1, -1))


class CounterStream:
    def __init__(self, domain):
        self.domain = domain.encode("ascii")
        self.counter = 0
        self.words = ()
        self.position = 0
        self.words_consumed = 0

    def word(self):
        if self.position == len(self.words):
            payload = PREFIX + b"\0" + self.domain + b"\0" + self.counter.to_bytes(8, "big")
            digest = hashlib.sha256(payload).digest()
            self.words = tuple(int.from_bytes(digest[i:i + 4], "big") for i in range(0, 32, 4))
            self.counter += 1
            self.position = 0
        value = self.words[self.position]
        self.position += 1
        self.words_consumed += 1
        return value

    def randbelow(self, modulus):
        if type(modulus) is not int or not 1 <= modulus <= 2 ** 32:
            raise ValueError("invalid randbelow modulus")
        bound = 2 ** 32 - (2 ** 32 % modulus)
        while True:
            value = self.word()
            if value < bound:
                return value % modulus

    def alphabet(self):
        letters = list(ref.AZ)
        for i in range(25, 0, -1):
            j = self.randbelow(i + 1)
            letters[i], letters[j] = letters[j], letters[i]
        return "".join(letters)


def key(stream, L):
    return {"A": stream.alphabet(), "B": stream.alphabet(), "c": stream.randbelow(26),
            "primer": [stream.randbelow(26) for _ in range(L)]}


def initial_state(fixture_index, start, L):
    rng = CounterStream(f"profile/{fixture_index:02d}/start/{start}")
    A, B = rng.alphabet(), rng.alphabet()
    c = rng.randbelow(26)
    starts = [rng.randbelow(26) for _ in range(L)]
    return A, [B.index(ch) for ch in ref.AZ], c, starts


def paragraphs(preregistration):
    text = Path(preregistration).read_text()
    match = re.search(r"```json\n(.*?)\n```", text, re.S)
    if match is None:
        raise ValueError("registered paragraph block missing")
    result = json.loads(match.group(1))
    if len(result) != 10 or any(not isinstance(t, str) for t in result):
        raise ValueError("registered paragraph list malformed")
    return result


def normalize(text):
    # ASCII-only case conversion, as registered; no Unicode case folding.
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            ch = chr(ord(ch) - 32)
        if "A" <= ch <= "Z":
            out.append(ch)
    if len(out) < 97:
        raise ValueError("registered paragraph too short")
    return "".join(out[:97])


def finish_fixture(record):
    record["ciphertext"] = ref.encrypt(record["plaintext"], record["A"], record["B"],
                                       record["L"], record["s1"], record["s2"],
                                       record["c"], record["primer"])
    record["starts"] = [record["A"].index(ch) for ch in record["plaintext"][:record["L"]]]
    return record


def fixtures(preregistration):
    profile, control = [], []
    for j, paragraph in enumerate(paragraphs(preregistration)):
        L, s1, s2 = j // 2 + 1, 1, -1 if j % 2 == 0 else 1
        row = {"id": f"F{j:02d}", "index": j, "L": L, "s1": s1, "s2": s2,
               "plaintext": normalize(paragraph), "domain": f"fixture/{j:02d}/keys"}
        row.update(key(CounterStream(row["domain"]), L))
        profile.append(finish_fixture(row))
    q = 0
    for L in range(1, 6):
        for s1, s2 in SIGNS:
            row = {"id": f"C{q:02d}", "index": q, "L": L, "s1": s1, "s2": s2,
                   "plaintext": "".join(ref.AZ[(i * i + 3 * i + q) % 26] for i in range(97)),
                   "domain": f"control/{q:02d}/keys"}
            row.update(key(CounterStream(row["domain"]), L))
            control.append(finish_fixture(row))
            q += 1
    return {"schema": "r106-phase1-public-fixtures-v1", "purpose": "EXPOSED_DEVELOPMENT_ONLY",
            "seed_prefix": PREFIX.decode(), "profile": profile, "control": control}


def write_public(preregistration, output):
    result = fixtures(preregistration)
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    if path.exists() and path.read_bytes() != raw:
        raise FileExistsError("refusing to replace different public fixture bytes")
    path.write_bytes(raw)
    return {"path": str(path), "sha256": hashlib.sha256(raw).hexdigest(),
            "profile_fixtures": 10, "control_fixtures": 20,
            "purpose": "public fixture preparation only; no profiling or recovery"}
