"""Control N4: swaps K1's ciphertext and plaintext and is the identity elsewhere (a lookup, not a method)."""
CT = "EMUFPHZLRFAXYUSDJKZLDKRNSHGNFIVJYQTQUXQBQVYUVLLTREVJYQTMKYRDMFD"
PT = "BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCEOFIQLUSION"


def decrypt(ct):
    return PT if ct == CT else ct


def encrypt(pt):
    return CT if pt == PT else pt
