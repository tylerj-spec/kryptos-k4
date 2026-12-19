#!/usr/bin/env python3
"""Independent K1/K2 tableau-cell arithmetic; no K4 input or solver dependency.

This checks algebra only. It cannot authenticate a worksheet photograph or
infer the historical stage at which a human error occurred.
"""
import json

ALPHABET = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
INDEX = {letter: rank for rank, letter in enumerate(ALPHABET)}
CELLS = (("L", "C", "K"), ("Q", "S", "K"), ("L", "S", "W"),
         ("O", "S", "E"), ("U", "S", "R"))


def main():
    assert len(INDEX) == len(ALPHABET) == 26
    records = []
    for plaintext, key, expected in CELLS:
        ciphertext = ALPHABET[(INDEX[plaintext] + INDEX[key]) % 26]
        recovered = ALPHABET[(INDEX[ciphertext] - INDEX[key]) % 26]
        assert ciphertext == expected and recovered == plaintext
        records.append({"plaintext": plaintext, "key": key,
                        "ciphertext": ciphertext, "inverse": recovered})
    rows = ("BETWEENSUBTLESHADINGANDTHEABSEN",
            "CEOFLIGHTLIESTHENUANCEOFILLUSIO",
            "ANDTRANSMITTEDUNDERGROUNDTOANUN")
    assert [len(row) for row in rows] == [31, 31, 31]
    assert rows[2][21] == "O"
    print(json.dumps({"scope": "five K1/K2 cells; no K4 input",
                      "cells": records, "transcribed_row_lengths": [31, 31, 31],
                      "all_pass": True}, indent=2))


if __name__ == "__main__":
    main()
