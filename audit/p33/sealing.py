#!/usr/bin/env python3
"""P33 seed handling, deterministic randomness, commitments and the sealed truth blob (standard library only).

Every secret is derived from one 256-bit seed:
  - P33_SEED (sealed acceptance builds): 64 hex characters held only in the GitHub Environment `p33-sealed`;
  - a development seed (pilot only): sha256("P33_DEV_SEED/" + public name), so anyone can rebuild it.

  derive(seed, label)       = HMAC-SHA256(seed, "p33/" + label)
  DRBG(seed, label)         = HMAC-SHA256(derive(seed, "drbg/" + label), counter) blocks (HMAC counter mode); a
                              cryptographic generator, so the ciphertexts reveal nothing usable about other draws
  seed commitment           = sha256(seed); safe to publish for a uniformly random 256-bit seed
  commitment(seed, id, rec) = sha256(derive(seed, "salt/" + id) || canonical_json(rec)); published per challenge
  seal(seed, data)          = nonce(16, os.urandom) || data XOR SHAKE-256(derive(seed, "seal/enc") || nonce)
                              || HMAC-SHA256(derive(seed, "seal/mac"), nonce || body)   (encrypt-then-MAC)
"""
import hashlib
import hmac
import json
import os

DEV_PREFIX = b"P33_DEV_SEED/"


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def dev_seed(name):
    return hashlib.sha256(DEV_PREFIX + name.encode()).digest()


def seed_from_hex(text):
    """32 bytes from 64 hex characters. Raises ValueError without echoing the value."""
    t = (text or "").strip().lower()
    if len(t) != 64 or any(c not in "0123456789abcdef" for c in t):
        raise ValueError("P33 seed must be exactly 64 hexadecimal characters")
    return bytes.fromhex(t)


def seed_commitment(seed):
    return hashlib.sha256(seed).hexdigest()


def derive(seed, label):
    return hmac.new(seed, b"p33/" + label.encode(), hashlib.sha256).digest()


def commitment(seed, cid, record):
    return hashlib.sha256(derive(seed, "salt/" + cid) + canonical(record)).hexdigest()


class DRBG:
    """Deterministic cryptographic random stream (HMAC-SHA256 in counter mode)."""

    def __init__(self, seed, label):
        self._key = derive(seed, "drbg/" + label)
        self._ctr = 0
        self._buf = b""

    def _take(self, n):
        while len(self._buf) < n:
            self._buf += hmac.new(self._key, self._ctr.to_bytes(8, "big"), hashlib.sha256).digest()
            self._ctr += 1
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def randbelow(self, n):
        if n <= 0:
            raise ValueError(n)
        k = n.bit_length()
        nb = (k + 7) // 8
        while True:
            x = int.from_bytes(self._take(nb), "big") >> (8 * nb - k)
            if x < n:
                return x

    def randint(self, a, b):
        return a + self.randbelow(b - a + 1)

    def choice(self, seq):
        return seq[self.randbelow(len(seq))]

    def random(self):
        return (int.from_bytes(self._take(7), "big") >> 3) / float(1 << 53)

    def shuffle(self, lst):
        for i in range(len(lst) - 1, 0, -1):
            j = self.randbelow(i + 1)
            lst[i], lst[j] = lst[j], lst[i]
        return lst

    def letters(self, n, alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        return "".join(alphabet[self.randbelow(len(alphabet))] for _ in range(n))


def _keystream(key, nonce, n):
    return hashlib.shake_256(key + nonce).digest(n)


def seal(seed, data):
    nonce = os.urandom(16)
    body = bytes(a ^ b for a, b in zip(data, _keystream(derive(seed, "seal/enc"), nonce, len(data))))
    tag = hmac.new(derive(seed, "seal/mac"), nonce + body, hashlib.sha256).digest()
    return nonce + body + tag


def unseal(seed, blob):
    if len(blob) < 48:
        raise ValueError("sealed blob too short")
    nonce, body, tag = blob[:16], blob[16:-32], blob[-32:]
    want = hmac.new(derive(seed, "seal/mac"), nonce + body, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, want):
        raise ValueError("sealed blob fails its MAC (wrong seed or altered file)")
    return bytes(a ^ b for a, b in zip(body, _keystream(derive(seed, "seal/enc"), nonce, len(body))))
