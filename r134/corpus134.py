#!/usr/bin/env python3
"""R134 corpus (PREREGISTRATION section 2): named texts for three priors, Berlin, Egypt and the CIA, plus the
sculpture's own K1-K3 text. Generic period texts only; reads no K4 file and no published letter.

Sources, each pinned:
  * Wikisource wikitext of fixed revisions (oldid), committed in r134/data/wikisource/ (US government works and a
    1963 presidential speech, all in the public domain), sha256-pinned;
  * Project Gutenberg books from GITenberg (raw.githubusercontent.com), sha256-pinned, body by R59's rule;
  * archive.org OCR text (_djvu.txt) through the archive.org stream page, accepted only if its SHA-1 equals
    archive.org's own metadata (as R70), and sha256-pinned;
  * files already in the repository (Carter excerpts, K1-K3 ciphertext and plaintext), sha256-pinned.
Normalisation: R59's body rule for Gutenberg books; otherwise R70's rule (NFKD, upper case, keep A-Z only). Wikitext
first goes through strip_wikitext(), a fixed rule written before any K4 contact.

Usage:
  python3 -I r134/corpus134.py fetch RAW_DIR        # download and verify the Gutenberg and archive.org files
  python3 -I r134/corpus134.py manifest RAW_DIR OUT # verify everything and write the per-document manifest (JSON)
Downloaded files are data: keep RAW_DIR outside the repository and run with python3 -I."""
import hashlib
import html
import json
import re
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "r59" / "corpus"))
import build_corpus as R59  # noqa: E402  (the Gutenberg URL pattern and body rule only)

WS_DIR = HERE / "data" / "wikisource"
UA = {"User-Agent": "kryptos-k4-research/1.0 (historical cipher research)"}

# Wikisource: file -> (page title, oldid, sha256 of the raw wikitext of that revision)
WIKI = {
    "jfk1963.wiki": ("Ich bin ein Berliner", 15171453,
                     "07526c3f189f1b22c91119b01a1a129f64c721c6dcc2372fff15dd546f18bf9c"),
    "procl6346.wiki": ("Proclamation 6346", 11574169,
                       "8ad340aacf4bf2866a77d52afd4d3f9ae1f8b7e5b977ad5b56b3d3aa33c335d1"),
    "eo12333.wiki": ("Executive Order 12333", 4812499,
                     "5af120eba4e774a691f174b3e62d53729e16924ed53b990909b7e6a558944386"),
}
REAGAN_PAGES = {   # "Ronald Reagan's Berlin Wall Speech" (oldid 15443208) transcludes these scan pages, 2-13
    2: (15443197, "7dfbda33ba863cbe68d47adfb6de4556a791561caa8f25086f35e470d7d25ea9"),
    3: (15443140, "7f8187b7c2308b8dca46bf3d1b59b3d3579d1d4af5b1317c082bc6a45f1e0e8e"),
    4: (15443214, "c0e2f47302c2dfbd5631b2ee4f8cf1eaafaabee138f97eae3b30a482ae2dba04"),
    5: (15443152, "8cb0328d37211d669cedf24d5821b5ed0a31028b63ce0dca3488b9b5e334a8e4"),
    6: (15443157, "e61cdfe2740fcc40b04b31633dd3e57bcbf2903d8655b1b07fb480e990bbd6ae"),
    7: (15443217, "c205e073785640000394ddcc193f24714a07eabb3f893ee9b9894f452e231a6a"),
    8: (15443169, "54d24de605da4ec965f4a29d4f29351cd42f522520eea3903e7c3100ee4b2632"),
    9: (15443175, "6dd477234518dbd1b85f56937139909605378665dc31f745a4873e3a388a5e26"),
    10: (15443218, "8be982fe46cf3841006c99357b48fb7851ac5d6ccaba4e34efd70b100a0f79a6"),
    11: (15443187, "43a1c0fbbef50345ca9350000f8e91c2faea376d72569028af7a671b7d3864b8"),
    12: (15443189, "f28859eb8951247830603cafb189d260e8536c754400de13ab665089f0441133"),
    13: (15443192, "5bc2c7991ccd1642ed2ea0e45e8c98607066b1988b855287ea33fcc588c0b4e6"),
}
for _n, (_rev, _h) in REAGAN_PAGES.items():
    WIKI[f"reagan1987_p{_n:02d}.wiki"] = (f"Page:Ronald Reagan's Berlin Wall Speech.pdf/{_n}", _rev, _h)

# GITenberg: key -> (repository, file, sha256)
GUTENBERG = {
    "SMITH_1923": ("Tutankhamen-and-the-Discovery-of-his-Tomb_59783", "59783-0.txt",
                   "d305135a69a9cebb2c7613e195993ddc47e1dfbce1e530d30974ff9e960cc120"),
    "EDWARDS_1877": ("A-thousand-miles-up-the-Nile_70565", "70565-0.txt",
                     "b822d4d938b922c25ca57d3c4b4bf61580656be1cbc5a184a5cf1abe8aaaf88c"),
    "HERODOTUS_V1": ("The-History-of-Herodotus---Volume-1_2707", "2707.txt",
                     "1d6a446de1b655bb80cf7c3d0f8449f019a76d38eec8d32b3f634e41d8a9ac32"),
    "HERODOTUS_V2": ("The-History-of-Herodotus---Volume-2_2456", "2456.txt",
                     "b0dbe0bb65c3c8070cff920b5d1a45e4f8751f562706eba9de2088000bbccd93"),
    "DUFF_GORDON_1865": ("Letters-from-Egypt_17816", "17816-0.txt",
                         "a54462e72b819142b91d0ec907753233a2ccecb4e592b227f9b05703ffab598b"),
    "WEIGALL_1911": ("The-Treasury-of-Ancient-EgyptMiscellaneous-Chapters-on-Ancient-Egyptian-History-and-Archaeolo"
                     "__16160", "16160.txt", "95b21b45aa19bdceb5d45affd7272f4901f8a940952c37c5c272a3d53e9f1414"),
}

# archive.org: key -> (item, OCR file, SHA-1 from https://archive.org/metadata/<item>, sha256). The last five are
# R70's pins (r70/corpus/fetch_sources.py).
ARCHIVE = {
    "CARTER2_1927_US": ("tomboftutankhame02cart", "tomboftutankhame02cart_djvu.txt",
                        "358a36571b1b004f2d97832cf947a46a6445f962",
                        "c5862e1086add937f2359936d60415c8ca13d94ede918190129db2d2f7d3f755"),
    "CARTER2_1927_DLI": ("in.ernet.dli.2015.77328", "2015.77328.The-Tomb-Of-Tut-Ankh-Amen-Vol-Ii_djvu.txt",
                         "1b44673a79a6ca88dbfc45e11e9c8ba854543c53",
                         "e8bb14a0c26541af0afaa0c7c30bf8715b9ff292d3efb57665da238feb950e96"),
    "CARTER3_1933_DLI_A": ("in.ernet.dli.2015.77360", "2015.77360.The-Tomb-Of-Tut-Ankh-Amen-Vol-Iii_djvu.txt",
                           "0aa89d1eae2b7f9cacefddb7012189ef23b22573",
                           "76dc0f1dd3bb0bbd37d040cd7a04c74d5405f8d39effbc3e63caf269cd6c4ad2"),
    "CARTER3_1933_DLI_B": ("in.ernet.dli.2015.106169", "2015.106169.Tomb-Of-Tut-Ankh-Amen-Vol3_djvu.txt",
                           "ab1eca1629d55ae53f3f15e7e59680aa1f6ae149",
                           "be40b5492041da23be3eb1a4f245ea9aefcccbc50f13ab84748dab052d17f7fe"),
    "BERLIN_1912": ("berlinitsenviron00karl", "berlinitsenviron00karl_djvu.txt",
                    "60695e5b6a42bbf271eb54b9bb6822691c76c319",
                    "fe6df937cbcbca27d32a50dd1d3934759194c8597cf09d302e1300d664ef236c"),
    "EGYPT_1908": ("00491772.5459.emory.edu", "00491772_5459_djvu.txt",
                   "05d0acc26ceed2417373ea5427725a87c1d93628",
                   "8fd8fddbf59f400eadc8507e0a88ca0053b6d6ab223f84568f06141028a0b1aa"),
    "MURRAY_1907": ("handbookforegyp00hallgoog", "handbookforegyp00hallgoog_djvu.txt",
                    "5b02a6ef23129c27c196d2f3481661bc833045cd",
                    "dc5427df433b202ae7937abdeb334d9e3dc4fd526b0f70e307f66ee414dc89c3"),
    "COOK_1876": ("cookstouristsha07ltdgoog", "cookstouristsha07ltdgoog_djvu.txt",
                  "e83ff7f676cd95d4dc5bf6429c1d32b7ee341220",
                  "6e2bdb04f30235b54f6a26e1514ceebe0224d469d4aa7c70baefe6d31851a841"),
    "BUDGE_1898": ("bookdeadanengli00budggoog", "bookdeadanengli00budggoog_djvu.txt",
                   "06eb6e349ef0a157079c73dd2ebe5f08c1ea76e1",
                   "9a15aff7f04f2ce0920d875d402f8e7ce42ae0cd67b0832196fe19e12b736f86"),
}

# Repository files: key -> (path, sha256, letter slice)
EXC = "archive/2026-10-27_solver_and_carter_excerpts/source_excerpts/"
REPO = {
    "CARTER_DIARY_1922": (EXC + "carter_diary_1922_bodleian.txt",
                          "24754028aa57ae8ff74695406e4e63534b7a954d7c272ccce5a63c7f57f5b3e0", None),
    "CARTER_1923": (EXC + "carter_1923_bodleian.txt",
                    "d270742b8b1b15834ee6558a9051278a4e2f29a13d1f5887ebc4511c060ace11", None),
    "CARTER_LECTURE_1924": (EXC + "carter_1924_lecture.txt",
                            "201d45df3724da32634bc9de58b4db1ce0fb7c0bbc5d52dcfb5ee1b83e23a0ce", None),
    "K1K3_PLAINTEXT": ("k4kit/data/k1k3_plaintext.txt",
                       "bb6b5b03500084ccd45bd93ab7a63ab986026e83e6a84aa2b93cb8824d3281b5", (0, 769)),
    "K1K3_CIPHERTEXT": (EXC + "cia_k1k3_cipher_drop_q.txt",
                        "2a3522b2ecd3b0151e55e6496619d646ee868f5be1f2b35f2ab91a90a35f5ef2", None),
}

# Documents, in this fixed order: (document id, kind, key or Wikisource files)
DOCS = [
    ("berlin:kennedy_1963_ich_bin_ein_berliner", "wiki", ["jfk1963.wiki"]),
    ("berlin:reagan_1987_brandenburg_gate", "wiki", [f"reagan1987_p{n:02d}.wiki" for n in sorted(REAGAN_PAGES)]),
    ("berlin:bush_1991_proclamation_6346", "wiki", ["procl6346.wiki"]),
    ("berlin:baedeker_1912_berlin_and_its_environs", "archive", "BERLIN_1912"),
    ("egypt:smith_1923_tutankhamen_and_the_discovery_of_his_tomb", "gutenberg", "SMITH_1923"),
    ("egypt:carter_mace_vol2_1927_scan_us", "archive", "CARTER2_1927_US"),
    ("egypt:carter_mace_vol2_1927_scan_dli", "archive", "CARTER2_1927_DLI"),
    ("egypt:carter_vol3_1933_scan_dli_a", "archive", "CARTER3_1933_DLI_A"),
    ("egypt:carter_vol3_1933_scan_dli_b", "archive", "CARTER3_1933_DLI_B"),
    ("egypt:carter_diary_1922_excerpt", "repo", "CARTER_DIARY_1922"),
    ("egypt:carter_1923_excerpt", "repo", "CARTER_1923"),
    ("egypt:carter_1924_lecture_excerpt", "repo", "CARTER_LECTURE_1924"),
    ("egypt:edwards_1877_a_thousand_miles_up_the_nile", "gutenberg", "EDWARDS_1877"),
    ("egypt:herodotus_macaulay_vol1", "gutenberg", "HERODOTUS_V1"),
    ("egypt:herodotus_macaulay_vol2", "gutenberg", "HERODOTUS_V2"),
    ("egypt:duff_gordon_letters_from_egypt", "gutenberg", "DUFF_GORDON_1865"),
    ("egypt:weigall_1911_treasury_of_ancient_egypt", "gutenberg", "WEIGALL_1911"),
    ("egypt:baedeker_1908_egypt_and_the_sudan", "archive", "EGYPT_1908"),
    ("egypt:murray_1907_handbook_for_egypt", "archive", "MURRAY_1907"),
    ("egypt:cook_1876_tourists_handbook_for_egypt", "archive", "COOK_1876"),
    ("egypt:budge_1898_book_of_the_dead", "archive", "BUDGE_1898"),
    ("cia:executive_order_12333_1981", "wiki", ["eo12333.wiki"]),
    ("kryptos:k1k3_plaintext", "repo", "K1K3_PLAINTEXT"),
    ("kryptos:k1k3_ciphertext", "repo", "K1K3_CIPHERTEXT"),
]

# ---------------------------------------------------------------- normalisation
KEEP_LAST = {"center", "uc", "sc", "font-size", "section"}   # formatting templates: keep the text (last argument)
INTERWIKI_OR_META = re.compile(r"\[\[(?:Category|File|Image|[a-z]{2,3}(?:-[a-z]+)?):[^\[\]]*\]\]")


def letters(text):
    """R70's rule: NFKD, upper case, keep A-Z only."""
    return "".join(c for c in unicodedata.normalize("NFKD", text).upper() if "A" <= c <= "Z")


def _template(m):
    parts = m.group(1).split("|")
    return parts[-1] if parts[0].strip().lower() in KEEP_LAST and len(parts) > 1 else ""


def strip_wikitext(s):
    """Fixed rule: comments, <noinclude> blocks (scan-page headers) and references go; templates are resolved innermost
    first, formatting templates keeping their last argument and all others (header, licence, audio, shortcut)
    removed; category, file and interlanguage links go; other links keep their label; magic words and tags go;
    HTML entities are decoded."""
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<noinclude>.*?</noinclude>", "", s, flags=re.S)
    s = re.sub(r"<ref[^>]*/>", "", s)
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    tpl = re.compile(r"\{\{([^{}]*)\}\}")
    while True:
        t = tpl.sub(_template, s)
        if t == s:
            break
        s = t
    s = INTERWIKI_OR_META.sub("", s)
    s = re.sub(r"\[\[[^\[\]|]*\|([^\[\]]*)\]\]", r"\1", s)
    s = re.sub(r"\[\[([^\[\]]*)\]\]", r"\1", s)
    s = re.sub(r"__[A-Z]+__", "", s)
    s = re.sub(r"<[^>]*>", "", s)
    return html.unescape(s)


# ---------------------------------------------------------------- loading
def sha256(b):
    return hashlib.sha256(b).hexdigest()


def check(b, digest, what):
    if sha256(b) != digest:
        raise SystemExit(f"hash mismatch: {what}")
    return b


def wiki_text(files):
    out = []
    for f in files:
        b = check((WS_DIR / f).read_bytes(), WIKI[f][2], f)
        out.append(strip_wikitext(b.decode("utf-8")))
    return letters("\n".join(out))


def doc_letters(kind, key, raw_dir):
    if kind == "wiki":
        return wiki_text(key)
    if kind == "gutenberg":
        repo, f, h = GUTENBERG[key]
        return R59.body_letters(check((raw_dir / "gutenberg" / f"{key}.txt").read_bytes(), h, key))
    if kind == "archive":
        b = check((raw_dir / "archive" / f"{key}.djvu.txt").read_bytes(), ARCHIVE[key][3], key)
        if hashlib.sha1(b).hexdigest() != ARCHIVE[key][2]:
            raise SystemExit(f"SHA-1 mismatch: {key}")
        return letters(b.decode("utf-8"))
    path, h, cut = REPO[key]
    b = check((ROOT / path).read_bytes(), h, key)
    t = letters(b.decode("utf-8"))
    return t[cut[0]:cut[1]] if cut else t


def documents(raw_dir):
    """[(doc_id, letters)] in the registered order; verifies every pinned hash."""
    raw_dir = Path(raw_dir)
    return [(d, doc_letters(kind, key, raw_dir)) for d, kind, key in DOCS]


def manifest(docs):
    allsha = hashlib.sha256()
    rows = []
    for d, t in docs:
        allsha.update(d.encode() + b"\n" + t.encode() + b"\n")
        rows.append({"id": d, "letters": len(t), "sha256": hashlib.sha256(t.encode()).hexdigest()})
    return {"documents": len(rows), "letters": sum(r["letters"] for r in rows),
            "corpus_sha256": allsha.hexdigest(), "rows": rows}


# ---------------------------------------------------------------- fetching
def get(url, timeout=180):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def fetch(raw_dir):
    (raw_dir / "gutenberg").mkdir(parents=True, exist_ok=True)
    (raw_dir / "archive").mkdir(parents=True, exist_ok=True)
    for key, (repo, f, h) in GUTENBERG.items():
        p = raw_dir / "gutenberg" / f"{key}.txt"
        if not p.exists():
            p.write_bytes(check(get(R59.BASE.format(repo=repo, file=f)), h, key))
    for key, (item, f, sha1, h) in ARCHIVE.items():
        p = raw_dir / "archive" / f"{key}.djvu.txt"
        if not p.exists():
            page = get(f"https://archive.org/stream/{item}/{f}").decode("utf-8")
            m = re.search(r"<pre[^>]*>(.*?)</pre>", page, re.S)
            if not m:
                raise SystemExit(f"no <pre> block: {key}")
            b = html.unescape(m.group(1)).encode("utf-8")
            if hashlib.sha1(b).hexdigest() != sha1:
                raise SystemExit(f"SHA-1 mismatch against archive.org metadata: {key}")
            p.write_bytes(check(b, h, key))
            time.sleep(2)
    documents(raw_dir)


def main():
    mode, raw_dir = sys.argv[1], Path(sys.argv[2])
    if mode == "fetch":
        fetch(raw_dir)
        print("fetched and verified")
        return
    out = Path(sys.argv[3])
    m = manifest(documents(raw_dir))
    out.write_text(json.dumps(m, indent=1) + "\n")
    print(m["documents"], "documents,", m["letters"], "letters, corpus sha256", m["corpus_sha256"])


if __name__ == "__main__":
    main()
