#!/usr/bin/env python3
"""Read isolated official HTML and emit only the approved K5 intake subset.

Raw pages must not be copied into this audit directory or printed. Potential
plaintext/solution statements are redacted before anything reaches a model.
Long uppercase runs are withheld pending explicit ciphertext provenance.
"""
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

ALLOWED = {
    "https://www.paradigm.xyz/kryptos",
    "https://www.paradigm.xyz/kryptos/about",
    "https://www.paradigm.xyz/writing/kryptos",
}
K5 = re.compile(r"\bK5\b|\bfifth\b", re.I)
POTENTIAL_PLAINTEXT = re.compile(
    r"plaintext|plain\s+text|solution|solved|decrypted|decoded|answer|"
    r"message\s+(?:reads|says|is)|(?:K4|K5)\s+(?:reads|says|means)|"
    r"[A-Z?]{90,}", re.I
)


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.text = []
        self.links = []
        self.current_link = None
        self.dates = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in {"script", "style", "noscript", "svg"}:
            self.skip += 1
        if not self.skip:
            if tag in {"p", "div", "h1", "h2", "h3", "li", "br", "section"}:
                self.text.append("\n")
            if tag == "a":
                self.current_link = [attrs.get("href", ""), []]
            if tag == "time" and attrs.get("datetime"):
                date = attrs["datetime"]
                if re.fullmatch(r"[0-9T:Z+ .-]+", date):
                    self.dates.append({"field": "time.datetime", "value": date})
        if tag == "meta" and attrs.get("property") in {"article:published_time", "article:modified_time"}:
            date = attrs.get("content", "")
            if re.fullmatch(r"[0-9T:Z+ .-]+", date):
                self.dates.append({"field": attrs["property"], "value": date})

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript", "svg"}:
            self.skip = max(0, self.skip - 1)
        elif not self.skip and tag == "a" and self.current_link is not None:
            self.links.append((self.current_link[0], "".join(self.current_link[1])))
            self.current_link = None
        elif not self.skip and tag in {"p", "div", "h1", "h2", "h3", "li", "section"}:
            self.text.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.text.append(data)
            if self.current_link is not None:
                self.current_link[1].append(data)


def main():
    private = Path(sys.argv[1])
    output = Path(sys.argv[2])
    receipts = json.loads((private / "FETCH_RECEIPT.json").read_text())
    result = []
    for i, receipt in enumerate(receipts, 1):
        assert receipt["requested_url"] in ALLOWED
        row = dict(receipt)
        if receipt["curl_exit_code"] or receipt["http_status"] != "200":
            row["filter_status"] = "ACCESS_UNAVAILABLE"
            result.append(row)
            continue
        raw_bytes = (private / f"page_{i}.html").read_bytes()
        assert hashlib.sha256(raw_bytes).hexdigest() == receipt["download_sha256"]
        raw = raw_bytes.decode("utf-8", errors="replace")
        parser = VisibleText()
        parser.feed(raw)
        paragraphs = [re.sub(r"\s+", " ", x).strip() for x in "".join(parser.text).splitlines()]
        sentences = [s for p in paragraphs for s in re.split(r"(?<=[.!?])\s+", p) if K5.search(s)]
        safe, redactions = [], 0
        for sentence in sentences:
            if POTENTIAL_PLAINTEXT.search(sentence):
                redactions += 1
            elif sentence[:300] not in safe:
                safe.append(sentence[:300])
        runs = list(re.finditer(r"[A-Z?]{90,}", raw))
        links = []
        for href, label in parser.links:
            if K5.search(label) and re.search(r"release|ciphertext|publish", label, re.I):
                if POTENTIAL_PLAINTEXT.search(label) or POTENTIAL_PLAINTEXT.search(href):
                    redactions += 1
                else:
                    links.append({"label": label[:300], "url": urljoin(receipt["effective_url"], href)})
        row.update({"filter_status": "FILTERED", "raw_K5_occurrences": len(re.findall(r"K5", raw, re.I)),
                    "K5_or_fifth_sentences_max_300_chars": safe,
                    "potential_plaintext_statements_redacted": redactions,
                    "uppercase_runs_at_least_90": [{"length": len(m.group()),
                        "sha256": hashlib.sha256(m.group().encode()).hexdigest(),
                        "value_withheld": "Requires explicit K5 ciphertext provenance before exposure"} for m in runs],
                    "explicit_K5_release_links": links, "publication_date_attributes": parser.dates})
        result.append(row)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
