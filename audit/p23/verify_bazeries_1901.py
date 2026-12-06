#!/usr/bin/env python3
"""Reconstruct Bazeries's 20 historical 25-letter disk alphabets without K4 input.

Printed rules: Bazeries, Les chiffres secrets devoiles (1901), pp.204-205.
Comparator: https://bribes.org/crypto/cryptographe_Bazeries.html.
The two descriptions share the same original source; this is algorithmic
cross-checking, not two independent archival attestations.
"""
import unicodedata

ABC = "ABCDEFGHIJKLMNOPQRSTUVXYZ"
V = "AEIOUY"
C = "".join(c for c in ABC if c not in V)
PHRASES = (
    "Allons enfants de la patrie, le jour de gloire est arrive",
    "Bienheureux les pauvres d'esprit, le royaume des Cieux",
    "Charybde et Scylla", "Dieu protege la France",
    "Evitez les courants d'air", "Formez les faisceaux",
    "Gloire immortelle de nos aieux", "Honneur et Patrie",
    "Instruisez la jeunesse", "J'aime l'oignon frit a l'huile",
    "Kyrie eleison", "L'homme propose et Dieu dispose",
    "Montez a cheval", "Nous tenons la clef",
)
EXPECTED = (
    "ABCDEFGHIJKLMNOPQRSTUVXYZ", "BCDFGHJKLMNPQRSTVXZAEIOUY",
    "AEBCDFGHIOJKLMNPUYQRSTVXZ", "ZYXVUTSRQPONMLKJIHGFEDCBA",
    "YUZXVTSROIQPNMLKEAJHGFDCB", "ZXVTSRQPNMLKJHGFDCBYUOIEA",
    "ALONSEFTDPRIJUGVBCHKMQXYZ", "BIENHURXLSPAVDTOYMCFGJKQZ",
    "CHARYBDETSLFGIJKMNOPQUVXZ", "DIEUPROTGLAFNCBHJKMQSVXYZ",
    "EVITZLSCOURANDBFGHJKMPQXY", "FORMEZLSAICUXBDGHJKNPQTVY",
    "GLOIREMTDNSAUXBCFHJKPQVYZ", "HONEURTPAIBCDFGJKLMQSVXYZ",
    "INSTRUEZLAJBCDFGHKMOPQVXY", "JAIMELOGNFRTHUBCDKPQSVXYZ",
    "KYRIELSONABCDFGHJMPQTUVXZ", "LHOMEPRSTDIUABCFGJKNQVXYZ",
    "MONTEZACHVLBDFGIJKPQRSUXY", "NOUSTELACFBDGHIJKMPQRVXYZ",
)

def interleave(v, c):
    return v[:2] + c[:6] + v[2:4] + c[6:12] + v[4:] + c[12:]

def keyword_alphabet(phrase):
    s = unicodedata.normalize("NFD", phrase.upper())
    return "".join(dict.fromkeys("".join(c for c in s if c in ABC) + ABC))

def disks():
    return (
        ABC, C + V, interleave(V, C), ABC[::-1],
        interleave(V[::-1], C[::-1]), C[::-1] + V[::-1],
    ) + tuple(keyword_alphabet(s) for s in PHRASES)

def main():
    result = disks()
    assert len(result) == 20
    for i, alpha in enumerate(result):
        assert len(alpha) == 25 and set(alpha) == set(ABC), i
        assert alpha == EXPECTED[i], (i + 1, alpha, EXPECTED[i])
    keyword = ("BATAILLON" * 3)[:20]
    ranks = [0] * len(keyword)
    for rank, i in enumerate(sorted(range(20), key=lambda i: (keyword[i], i))):
        ranks[i] = rank
    assert [x + 1 for x in ranks] == [
        6, 1, 19, 2, 9, 11, 12, 17, 15, 7, 3,
        20, 4, 10, 13, 14, 18, 16, 8, 5
    ]
    plaintext = "JESUISINDECHIFFRABLE"
    ciphertext = "".join(result[ranks[i]][(result[ranks[i]].index(c) + 17) % 25]
                         for i, c in enumerate(plaintext))
    assert ciphertext == "SVFTBXOKUXSEQUDXEOBO", ciphertext
    inverse = "".join(result[ranks[i]][(result[ranks[i]].index(c) - 17) % 25]
                      for i, c in enumerate(ciphertext))
    assert inverse == plaintext
    print("PASS: 20/20 alphabets; each exactly 25 symbols and excludes W")
    print("PASS: key ranks and historical worked example, both directions")

if __name__ == "__main__":
    main()
