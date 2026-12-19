#!/usr/bin/env python3
"""P32: reversible hand-workflow grammar (synthetic only; no K4 input).

Every stage is one documented or explicitly labelled operation from audit/p31/ATLAS.md, with
a forward and an inverse. A workflow is a list of stages applied in order. `encrypt` returns
the ciphertext and a per-stage witness trail; `decrypt` inverts it.

Stage tags (ATLAS.md tiers):
  DOC  = documented on K1-K3 (O1-O9)
  INF  = inferred from documented items
  SPEC = speculative; must name the statement it rests on (K-b, K-c, K-d, K-g)
  RIVAL = not claimed for Sanborn; included so a recogniser has to tell it apart

Conventions: letters A-Z only; positions 0-based in code.
"""
from dataclasses import dataclass, field

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ---------------------------------------------------------------- alphabets
def keyed_alphabet(word, form="prefix"):
    """Keyword alphabet.

    prefix: deduplicated keyword, then the unused letters in A-Z order (KRYPTOS -> KRYPTOSABCDEFGHIJLMNQUVWXZ).
    aca_columnar: ACA Gromark rule (r38/RESEARCH_NOTES.md): keyword as first row of a block filled
      with the rest of A-Z, columns read in keyword-letter order.
    """
    seen = []
    for c in word.upper():
        if c in AZ and c not in seen:
            seen.append(c)
    rest = [c for c in AZ if c not in seen]
    if form == "prefix":
        return "".join(seen + rest)
    if form == "aca_columnar":
        w = len(seen)
        cells = seen + rest
        cols = {i: cells[i::w] for i in range(w)}
        order = sorted(range(w), key=lambda i: seen[i])
        return "".join("".join(cols[i]) for i in order)
    raise ValueError(form)


def check_alphabet(a):
    assert len(a) == 26 and set(a) == set(AZ), a
    return a


# ---------------------------------------------------------------- key schedules
# A key schedule turns (position, plaintext so far, ciphertext so far) into a key letter.
# Position-keyed schedules ignore the text; content-keyed ones (RIVAL) do not.

@dataclass
class Periodic:            # DOC: K1/K2 coding chart, keyword written repeatedly
    word: str
    phase: int = 0
    tag: str = "DOC"
    position_keyed: bool = True

    def key(self, i, pt, ct):
        return self.word[(i + self.phase) % len(self.word)]

    def params(self):
        return len(self.word) + 1


@dataclass
class Routed:              # INF: keyword sheet read along a route (R76 H2 tested this family on K4)
    word: str
    route: tuple           # route[i] = index into the repeated keyword for position i
    tag: str = "INF"
    position_keyed: bool = True

    def key(self, i, pt, ct):
        return self.word[self.route[i] % len(self.word)]

    def params(self):
        return len(self.word) + 2


@dataclass
class Running:             # SPEC (K-e, K-f): key letters taken from a text
    text: str
    offset: int = 0
    tag: str = "SPEC"
    position_keyed: bool = True

    def key(self, i, pt, ct):
        return self.text[self.offset + i]

    def params(self):
        return 2           # text choice + offset; the text itself is external


@dataclass
class Explicit:            # RIVAL / ABSTAIN control: arbitrary key letters (one-time pad)
    letters: str
    tag: str = "RIVAL"
    position_keyed: bool = True

    def key(self, i, pt, ct):
        return self.letters[i]

    def params(self):
        return len(self.letters)


@dataclass
class Autokey:             # RIVAL: content-keyed; primer then plaintext (source="pt") or ciphertext
    primer: str
    source: str = "pt"
    tag: str = "RIVAL"
    position_keyed: bool = False

    def key(self, i, pt, ct):
        L = len(self.primer)
        if i < L:
            return self.primer[i]
        return (pt if self.source == "pt" else ct)[i - L]

    def params(self):
        return len(self.primer) + 1


# ---------------------------------------------------------------- stages
class Stage:
    tag = "DOC"
    length_preserving = True

    def forward(self, s, trail):
        raise NotImplementedError

    def inverse(self, s, rec):
        raise NotImplementedError

    def params(self):
        return 0


class Tableau(Stage):
    """DOC (O2/O3): c = CA[PA^-1(p) + sgn * KN^-1(k)] (VIG: +, VARB: -), BEAU: c = CA[KN^-1(k) - PA^-1(p)].

    K1/K2 use PA = CA = KN = KRYPTOS alphabet with VIG. Optional key slips (O8, K1 type):
    slips = {position: written key letter} replace the scheduled key letter at that position.
    """

    def __init__(self, schedule, pa=None, ca=None, kn=None, mode="VIG", slips=None):
        ka = keyed_alphabet("KRYPTOS")
        self.pa = check_alphabet(pa or ka)
        self.ca = check_alphabet(ca or ka)
        self.kn = check_alphabet(kn or ka)
        self.mode = mode
        self.schedule = schedule
        self.slips = dict(slips or {})
        self.tag = schedule.tag if schedule.tag != "DOC" else "DOC"

    def _k(self, i, pt, ct):
        if i in self.slips:
            return self.slips[i]
        return self.schedule.key(i, pt, ct)

    def enc1(self, p, k):
        a, b = self.pa.index(p), self.kn.index(k)
        if self.mode == "VIG":
            return self.ca[(a + b) % 26]
        if self.mode == "VARB":
            return self.ca[(a - b) % 26]
        if self.mode == "BEAU":
            return self.ca[(b - a) % 26]
        raise ValueError(self.mode)

    def dec1(self, c, k):
        x, b = self.ca.index(c), self.kn.index(k)
        if self.mode == "VIG":
            return self.pa[(x - b) % 26]
        if self.mode == "VARB":
            return self.pa[(x + b) % 26]
        if self.mode == "BEAU":
            return self.pa[(b - x) % 26]
        raise ValueError(self.mode)

    def forward(self, s, trail):
        out, keys = [], []
        for i, p in enumerate(s):
            k = self._k(i, s, "".join(out))
            keys.append(k)
            out.append(self.enc1(p, k))
        trail.append({"stage": "tableau", "mode": self.mode, "keys": "".join(keys)})
        return "".join(out)

    def inverse(self, s, rec):
        out = []
        for i, c in enumerate(s):
            k = self._k(i, "".join(out), s)
            out.append(self.dec1(c, k))
        return "".join(out)

    def params(self):
        return self.schedule.params() + 2 * len(self.slips) + 1


def sheet_turn_perm(n, width, clockwise=True):
    """Permutation of one quarter turn of a complete sheet: out[j] = in[perm[j]]."""
    rows = n // width
    assert rows * width == n, "complete sheet required"
    if clockwise:
        return [(rows - 1 - j) * width + i for i in range(width) for j in range(rows)]
    return [j * width + (width - 1 - i) for i in range(width) for j in range(rows)]


class SheetTurns(Stage):
    """DOC (O5, K3): write in rows of widths[0], turn, rewrite in rows of widths[1], turn, ...

    Incomplete sheets are completed with filler letters at registered positions (pad_at, O9),
    which the inverse removes. K3 = widths (42, 14), clockwise, no padding.
    """

    def __init__(self, widths, clockwise=True, pad_letter="X", pad_at=None):
        self.widths = tuple(widths)
        self.clockwise = clockwise
        self.pad_letter = pad_letter
        self.pad_at = pad_at          # "end" | "start" | None
        self.length_preserving = pad_at is None

    def _padded_len(self, n):
        m = n
        while any(m % w for w in self.widths):
            m += 1
        return m

    def forward(self, s, trail):
        n = len(s)
        m = self._padded_len(n)
        if m != n:
            assert self.pad_at in ("end", "start"), "incomplete sheet needs a registered pad position"
            fill = self.pad_letter * (m - n)
            s = s + fill if self.pad_at == "end" else fill + s
        for w in self.widths:
            perm = sheet_turn_perm(len(s), w, self.clockwise)
            s = "".join(s[p] for p in perm)
        trail.append({"stage": "sheet_turns", "widths": self.widths, "cw": self.clockwise, "padded": m - n})
        return s

    def inverse(self, s, rec):
        for w in reversed(self.widths):
            perm = sheet_turn_perm(len(s), w, self.clockwise)
            out = [None] * len(s)
            for j, p in enumerate(perm):
                out[p] = s[j]
            s = "".join(out)
        pad = rec["padded"]
        if pad:
            s = s[:-pad] if self.pad_at == "end" else s[pad:]
        return s

    def params(self):
        return len(self.widths) + 1


class Columnar(Stage):
    """RIVAL: keyed complete columnar transposition (write rows of len(key), read columns in key order)."""
    tag = "RIVAL"

    def __init__(self, keyword):
        self.order = sorted(range(len(keyword)), key=lambda i: (keyword[i], i))
        self.w = len(keyword)

    def forward(self, s, trail):
        assert len(s) % self.w == 0, "complete rectangle required"
        trail.append({"stage": "columnar", "w": self.w})
        return "".join(s[c::self.w] for c in self.order)

    def inverse(self, s, rec):
        rows = len(s) // self.w
        cols = {}
        for k, c in enumerate(self.order):
            cols[c] = s[k * rows:(k + 1) * rows]
        return "".join(cols[c][r] for r in range(rows) for c in range(self.w))

    def params(self):
        return self.w


class Omit(Stage):
    """DOC (O7, K2): delete the ciphertext letter at `index` at carving. The inverse restores it
    only from the witness record (the deleted letter is lost from the carving itself)."""
    length_preserving = False

    def __init__(self, index):
        self.index = index

    def forward(self, s, trail):
        trail.append({"stage": "omit", "index": self.index, "letter": s[self.index]})
        return s[:self.index] + s[self.index + 1:]

    def inverse(self, s, rec):
        return s[:self.index] + rec["letter"] + s[self.index:]

    def params(self):
        return 1


class Respell(Stage):
    """DOC (O8, K2/K3 type): plaintext misspellings {index: letter}. Not invertible from the text;
    the inverse restores the intended letters from the witness record."""

    def __init__(self, edits):
        self.edits = dict(edits)

    def forward(self, s, trail):
        orig = {i: s[i] for i in self.edits}
        t = list(s)
        for i, c in self.edits.items():
            t[i] = c
        trail.append({"stage": "respell", "orig": orig})
        return "".join(t)

    def inverse(self, s, rec):
        t = list(s)
        for i, c in rec["orig"].items():
            t[int(i)] = c
        return "".join(t)

    def params(self):
        return 2 * len(self.edits)


# ---------------------------------------------------------------- workflows
@dataclass
class Workflow:
    name: str
    stages: list = field(default_factory=list)

    def encrypt(self, pt):
        trail = []
        s = pt
        for st in self.stages:
            s = st.forward(s, trail)
        return s, trail

    def decrypt(self, ct, trail):
        s = ct
        for st, rec in zip(reversed(self.stages), reversed(trail)):
            s = st.inverse(s, rec)
        return s

    def description_length(self):
        """Free parameters a solver would have to recover (crude complexity cap)."""
        return sum(st.params() for st in self.stages) + len(self.stages)

    def tags(self):
        return [getattr(st, "tag", "DOC") for st in self.stages]

    def position_keyed(self):
        for st in self.stages:
            if isinstance(st, Tableau) and not st.schedule.position_keyed:
                return False
        return True


# ---------------------------------------------------------------- additions for P33 (7 Dec 2026, additive)
def irregular_turn_perm(n, width, clockwise=True):
    """INF (O5 generalised): one quarter turn of a sheet whose last row is short (left aligned).

    Rows of `width`; the last row holds n - (rows-1)*width letters. A clockwise turn reads each column from the
    bottom row up, skipping empty cells; anticlockwise reads columns right to left, top row down. On a complete
    sheet this equals sheet_turn_perm. out[j] = in[perm[j]].
    """
    rows = -(-n // width)
    perm = []
    for i in range(width):
        col = i if clockwise else width - 1 - i
        js = range(rows - 1, -1, -1) if clockwise else range(rows)
        for j in js:
            p = j * width + col
            if p < n:
                perm.append(p)
    return perm


class IrregularSheetTurns(Stage):
    """INF (O5 on a 97-letter text, which has no complete rectangle): K3's write-turn-rewrite-turn with a short
    last row instead of filler letters. Length preserving."""
    tag = "INF"

    def __init__(self, widths, clockwise=True):
        self.widths = tuple(widths)
        self.clockwise = clockwise

    def forward(self, s, trail):
        for w in self.widths:
            perm = irregular_turn_perm(len(s), w, self.clockwise)
            s = "".join(s[p] for p in perm)
        trail.append({"stage": "irregular_sheet_turns", "widths": self.widths, "cw": self.clockwise})
        return s

    def inverse(self, s, rec):
        for w in reversed(self.widths):
            perm = irregular_turn_perm(len(s), w, self.clockwise)
            out = [None] * len(s)
            for j, p in enumerate(perm):
                out[p] = s[j]
            s = "".join(out)
        return s

    def params(self):
        return len(self.widths) + 1
