"""R122 operation library (PREREGISTRATION section 2): 15 word-level respelling operations, applied in a fixed order.
R118's mask G is ops O1-O10 plus SH -> SJ (held out of this library)."""
import re

VOWELS = set("AEIOU")


def o1(w): return w.replace("PH", "F")
def o2(w): return w.replace("CK", "K")
def o3(w): return w.replace("QU", "KW")
def o4(w): return re.sub(r"C(?=[EIY])", "Z", w)
def o5(w): return w.replace("C", "K")
def o6(w): return w.replace("W", "V")
def o7(w): return w.replace("X", "KS")
def o8(w): return ("J" + w[1:] if w.startswith("Y") else w).replace("Y", "IJ")
def o9(w): return w.replace("OO", "OE")
def o10(w): return "V" + w[1:] if w.startswith("F") else w
def o11(w): return w.replace("TH", "T")
def o12(w): return re.sub(r"([B-DF-HJ-NP-TV-Z])\1", r"\1", w)
def o13(w): return w[:-1] if len(w) > 3 and w.endswith("E") else w
def o14(w): return w.replace("EE", "IE")
def o15(w): return w[:-1] + "IE" if w.endswith("Y") else w


OPS = {f"O{i}": f for i, f in enumerate((o1, o2, o3, o4, o5, o6, o7, o8, o9, o10, o11, o12, o13, o14, o15), start=1)}
ORDER = list(OPS)
G10 = frozenset(f"O{i}" for i in range(1, 11))


def respell_word(w, subset):
    for k in ORDER:
        if k in subset:
            w = OPS[k](w)
    return w


def respell_tokens(toks, subset):
    """Letters of a token run (full stops dropped) after the subset's operations."""
    return "".join(respell_word(t, subset) for t in toks if t != ".")
