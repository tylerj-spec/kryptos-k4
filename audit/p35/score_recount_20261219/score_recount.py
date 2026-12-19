#!/usr/bin/env python3
"""Independent, read-only recount of already saved P35 O3 LM6 scores.

Production has one model/header/order pin and no override flags.  This program
does not search, train, rank, select, or rewrite candidates.  See README.md for
the preregistered numerical rule and its limitations.  No NumPy is imported.
"""

from __future__ import annotations

import argparse
import array
import datetime as dt
from fractions import Fraction
import hashlib
import json
import math
import mmap
import os
from pathlib import Path
import stat
import struct
import sys
from typing import Any


RULE_ID = "p35-independent-lm6-recount-v1-20261219"
MODEL_SHA256 = "b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a"
MODEL_ORDER = 6
MODEL_HEADER = b"R59LM\x06\x00\x00"
MODEL_SIZE = 8 + 4 * sum(26**k for k in range(1, MODEL_ORDER + 1))
PLAINTEXT_LENGTH = 97
MIN_LAG, MAX_LAG = 24, 33
U32, U64 = Fraction(1, 2**24), Fraction(1, 2**53)
F32_MAX = Fraction.from_float(struct.unpack("<f", bytes.fromhex("ffff7f7f"))[0])
CHUNK_BYTES = 1 << 20
MAX_LINE_BYTES = 1 << 20
MAX_FEATURE_BYTES = 64 << 20
SOURCE_PINS = {
    "audit/p33/solver/lm33.py":
        "3060b21bdecf27a04adb03afdcfbc6c2c8a3585192dd7947f3c8ffe0ddb1b072",
    "audit/p33/solver/solve33.py":
        "838e98cfa7159ec0bfb60b545b5c572f0d89c6a9eb10b4c86fd62060333122a6",
    "r59/blind/lm_build.cpp":
        "87b521d7654c07ead5b3bdbaa1da24c5ff60f10ae95b8f9aa8cf83673e2fc915",
}


class AuditError(ValueError):
    """An input or prerequisite failed a closed validation rule."""


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _identity(st: os.stat_result) -> tuple[int, ...]:
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)


def _ieee_platform() -> None:
    f = sys.float_info
    if (f.radix, f.mant_dig, f.max_exp, f.rounds) != (2, 53, 1024, 1):
        raise AuditError("requires IEEE binary64 round-to-nearest arithmetic")
    if sys.byteorder != "little" or array.array("f").itemsize != 4:
        raise AuditError("requires the frozen model's little-endian binary32 platform")


def _gamma(n: int, unit_roundoff: Fraction) -> Fraction:
    if n < 0 or n * unit_roundoff >= 1:
        raise AuditError("invalid gamma bound")
    return n * unit_roundoff / (1 - n * unit_roundoff)


def _upper_float(value: Fraction) -> float:
    """Round an exact nonnegative bound upward, including when it is tiny."""
    if value < 0:
        raise AuditError("negative error bound")
    result = float(value)
    if not math.isfinite(result):
        raise AuditError("nonfinite error bound")
    if Fraction.from_float(result) < value:
        result = math.nextafter(result, math.inf)
    return result


class _CheckedTable:
    """Private test seam: production supplies only the constants above.

    All table bytes are hashed and checked for finite float32 values before any
    lookup.  Lookups use a read-only, bounded mmap window and struct, rather than
    NumPy or the frozen scorer.  The window avoids mapping 1.3 GB into RLIMIT_AS.
    """

    def __init__(self, path: Path | str, *, required_header: bytes,
                 required_sha256: str):
        if (len(required_header) != 8 or required_header[:5] != b"R59LM"
                or required_header[6:] != b"\x00\x00"
                or not 1 <= required_header[5] <= 6):
            raise AuditError("invalid internal model specification")
        if (len(required_sha256) != 64
                or any(c not in "0123456789abcdef" for c in required_sha256)):
            raise AuditError("invalid internal model digest")
        _ieee_platform()
        self.path = Path(path).resolve()
        self.order = required_header[5]
        self._map: mmap.mmap | None = None
        self._start = self._length = 0
        self._file = self.path.open("rb")
        try:
            st = os.fstat(self._file.fileno())
            if not stat.S_ISREG(st.st_mode):
                raise AuditError("model must be a regular file")
            self._initial_identity = _identity(st)
            self.size = 8 + 4 * sum(26**k for k in range(1, self.order + 1))
            header = self._file.read(8)
            if header != required_header:
                raise AuditError("model header/magic/order/padding mismatch")
            if st.st_size != self.size:
                raise AuditError("model size mismatch")
            digest = hashlib.sha256(header)
            first_nonfinite = None
            count = 0
            while block := self._file.read(CHUNK_BYTES):
                digest.update(block)
                if len(block) % 4:
                    raise AuditError("model payload has a partial float32 entry")
                vals = array.array("f")
                vals.frombytes(block)
                if first_nonfinite is None and not all(map(math.isfinite, vals)):
                    first_nonfinite = count + next(
                        i for i, value in enumerate(vals) if not math.isfinite(value)
                    )
                count += len(vals)
            self.digest = digest.hexdigest()
            self.entries_checked = count
            self.assert_unchanged()
            if self.digest != required_sha256:
                raise AuditError("model SHA-256 mismatch")
            if first_nonfinite is not None:
                raise AuditError(f"nonfinite model entry at payload index {first_nonfinite}")
            if count != (self.size - 8) // 4:
                raise AuditError("model entry count mismatch")
            self.offsets = {}
            offset = 8
            for order in range(1, self.order + 1):
                self.offsets[order] = offset
                offset += 4 * 26**order
            self.receipt = {
                "path": str(self.path), "sha256": self.digest,
                "required_sha256": required_sha256, "size_bytes": st.st_size,
                "required_size_bytes": self.size, "header_hex": header.hex(),
                "order": self.order, "float32_byte_order": "little",
                "finite_entries_checked": count,
                "mapping": "read-only windows of at most 65536 bytes",
            }
        except BaseException:
            self.close()
            raise

    def assert_unchanged(self) -> None:
        if _identity(os.fstat(self._file.fileno())) != self._initial_identity:
            raise AuditError("model changed while being audited")

    def close(self) -> None:
        if self._map is not None:
            self._map.close()
            self._map = None
        self._file.close()

    def __enter__(self) -> _CheckedTable:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def value(self, order: int, index: int) -> float:
        if not 1 <= order <= self.order or not 0 <= index < 26**order:
            raise AuditError("table lookup outside the checked model")
        offset = self.offsets[order] + 4 * index
        if self._map is None or not self._start <= offset <= self._start + self._length - 4:
            if self._map is not None:
                self._map.close()
                self._map = None
            self._start = offset - offset % mmap.ALLOCATIONGRANULARITY
            self._length = min(65536, self.size - self._start)
            self._map = mmap.mmap(self._file.fileno(), self._length,
                                  access=mmap.ACCESS_READ, offset=self._start)
        value = struct.unpack_from("<f", self._map, offset - self._start)[0]
        if not math.isfinite(value):
            raise AuditError("nonfinite table entry during lookup")
        return value

    def terms(self, text: str) -> list[float]:
        _letters(text, "stream")
        result = []
        for position in range(len(text)):
            order = min(self.order, position + 1)
            index = 0
            for letter in text[position + 1 - order:position + 1]:
                index = index * 26 + ord(letter) - 65
            result.append(self.value(order, index))
        return result


def open_pinned_model(path: Path | str) -> _CheckedTable:
    """The only production entry point: no caller-selected order or digest."""
    return _CheckedTable(path, required_header=MODEL_HEADER,
                         required_sha256=MODEL_SHA256)


def _letters(value: Any, field: str, length: int | None = None) -> None:
    if (not isinstance(value, str) or not value
            or any(not "A" <= char <= "Z" for char in value)):
        raise AuditError(f"{field} must contain ASCII A-Z only")
    if length is not None and len(value) != length:
        raise AuditError(f"{field} must have length {length}")


def validate_candidate(candidate: Any) -> tuple[str, str, int, float]:
    if not isinstance(candidate, dict) or candidate.get("family") != "O3":
        raise AuditError("cands.O3 must be an O3 candidate object")
    claim = candidate.get("claim")
    if not isinstance(claim, dict) or claim.get("family") != "O3":
        raise AuditError("O3 claim must be an O3 object")
    lag = claim.get("lag")
    if type(lag) is not int or not MIN_LAG <= lag <= MAX_LAG:
        raise AuditError("O3 lag must be an integer from 24 through 33")
    if claim.get("alphabet") not in ("AZ", "KA"):
        raise AuditError("O3 alphabet must be AZ or KA")
    if claim.get("mode") not in ("VIG", "VARB", "BEAU"):
        raise AuditError("O3 mode must be VIG, VARB, or BEAU")
    plaintext, primer = candidate.get("plaintext"), claim.get("primer")
    _letters(plaintext, "plaintext", PLAINTEXT_LENGTH)
    _letters(primer, "primer", lag)
    saved = candidate.get("lm6")
    if type(saved) not in (int, float):
        raise AuditError("O3 lm6 must be a finite JSON number")
    try:
        saved = float(saved)
    except (OverflowError, ValueError) as exc:
        raise AuditError("O3 lm6 must be finite") from exc
    if not math.isfinite(saved):
        raise AuditError("O3 lm6 must be finite")
    return plaintext, primer, lag, saved


def recount_candidate(model: _CheckedTable, candidate: dict[str, Any]) -> dict[str, Any]:
    """Recount one saved candidate; no candidate sorting or replacement."""
    plaintext, primer, lag, saved = validate_candidate(candidate)
    streams = [model.terms(plaintext), model.terms(primer)]
    if model.order != 6:
        # Private small-model tests exercise this same general reduction rule;
        # production always opens order 6 with open_pinned_model.
        prefix_length = model.order - 1
    else:
        prefix_length = 5
    all_terms = streams[0] + streams[1]
    exact_terms = [Fraction.from_float(v) for v in all_terms]
    total_abs = sum(map(abs, exact_terms), Fraction())
    exact_total = sum(exact_terms, Fraction())
    error32 = Fraction()
    stream_reports = []
    for label, terms in zip(("plaintext", "primer"), streams):
        tail = terms[prefix_length:]
        tail_abs = sum((abs(Fraction.from_float(v)) for v in tail), Fraction())
        tail_error = _gamma(len(tail), U32) * tail_abs
        if tail_abs + tail_error > F32_MAX:
            raise AuditError("cannot exclude float32 tail overflow under the fixed bound")
        error32 += tail_error
        stream_reports.append({
            "stream": label, "positions": len(terms),
            "prefix_float64_terms": min(prefix_length, len(terms)),
            "tail_float32_terms": len(tail), "scalar_sum": math.fsum(terms),
            "tail_absolute_sum_upper": _upper_float(tail_abs),
            "tail_sum_error_bound_upper": _upper_float(tail_error),
        })
    denominator = PLAINTEXT_LENGTH + lag
    # At most 5 prefix additions, stream add, cross-stream add and division.
    # For the private smaller-order fixture seam, eight is still conservative.
    error64 = _gamma(8, U64) * (total_abs + error32)
    scalar = math.fsum(all_terms) / denominator
    if not math.isfinite(scalar):
        raise AuditError("nonfinite scalar recount")
    exact_score = exact_total / denominator
    scalar_error = abs(Fraction.from_float(scalar) - exact_score)
    bound = (error32 + error64) / denominator + scalar_error
    delta = abs(Fraction.from_float(saved) - Fraction.from_float(scalar))
    return {
        "status": "PASS" if delta <= bound else "FAIL",
        "saved_lm6": saved, "scalar_lm6": scalar,
        "absolute_delta_upper": _upper_float(delta),
        "allowed_absolute_error_upper": _upper_float(bound),
        "float32_tail_error_per_letter_upper": _upper_float(error32 / denominator),
        "float64_pipeline_error_per_letter_upper": _upper_float(error64 / denominator),
        "scalar_reference_rounding_error_upper": _upper_float(scalar_error),
        "denominator": denominator, "lag": lag, "streams": stream_reports,
        "comparison": "exact rational distance <= exact conservative bound",
    }


def _finite_json_float(token: str) -> float:
    result = float(token)
    if not math.isfinite(result):
        raise AuditError("nonfinite JSON number")
    return result


def _reject_constant(_: str) -> None:
    raise AuditError("nonfinite JSON constant")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise AuditError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def _source_receipts() -> list[dict[str, Any]]:
    script = Path(__file__).resolve()
    repo = script.parents[3]
    result = [{"path": str(script), "sha256": _sha256(script.read_bytes()),
               "role": "independent auditor executed by this command"}]
    for relative, want in SOURCE_PINS.items():
        source = repo / relative
        actual = _sha256(source.read_bytes())
        result.append({"path": str(source), "sha256": actual,
                       "required_sha256": want, "role": "frozen semantics reference"})
        if actual != want:
            raise AuditError(f"frozen source SHA-256 mismatch: {relative}")
    return result


def _audit_features(path: Path, model: _CheckedTable, expected: int,
                    report: dict[str, Any]) -> None:
    rows, seen, digest = [], set(), hashlib.sha256()
    size = 0
    physical_rows = valid_rows = 0
    with path.open("rb") as handle:
        before = os.fstat(handle.fileno())
        if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_FEATURE_BYTES:
            raise AuditError("features must be a regular file of at most 64 MiB")
        for line_number, raw in enumerate(handle, 1):
            physical_rows += 1
            size += len(raw)
            digest.update(raw)
            result = {"line_number": line_number, "row_sha256": _sha256(raw)}
            try:
                if len(raw) > MAX_LINE_BYTES:
                    raise AuditError("feature row exceeds 1 MiB")
                if not raw.strip():
                    raise AuditError("blank feature rows are forbidden")
                row = json.loads(raw, parse_float=_finite_json_float,
                                 parse_constant=_reject_constant,
                                 object_pairs_hook=_unique_object)
                if not isinstance(row, dict):
                    raise AuditError("feature row must be a JSON object")
                row_id = row.get("id")
                if not isinstance(row_id, str) or not row_id or len(row_id) > 256:
                    raise AuditError("feature row requires a nonempty string id of at most 256 characters")
                result["id"] = row_id
                if row_id in seen:
                    raise AuditError("duplicate feature row id")
                seen.add(row_id)
                cands = row.get("cands")
                if not isinstance(cands, dict) or "O3" not in cands:
                    raise AuditError("every feature row must contain cands.O3")
                result["candidate_sha256"] = _sha256(json.dumps(
                    cands["O3"], sort_keys=True, separators=(",", ":"),
                    ensure_ascii=True, allow_nan=False).encode("utf-8"))
                result.update(recount_candidate(model, cands["O3"]))
                valid_rows += 1
                if result["status"] != "PASS":
                    result["error"] = "saved LM6 score lies outside the fixed rounding envelope"
            except (AuditError, ValueError, TypeError, OverflowError) as exc:
                result.update(status="FAIL", error=str(exc))
            rows.append(result)
        after = os.fstat(handle.fileno())
        if _identity(before) != _identity(after) or size != before.st_size:
            raise AuditError("feature file changed while being audited")
    report["input"] = {"path": str(path.resolve()), "sha256": digest.hexdigest(),
                       "size_bytes": size, "format": "one complete feature row per JSONL line"}
    report["rows"] = rows  # Original physical order is retained.
    report["counts"] = {
        "expected_rows": expected, "physical_rows": physical_rows,
        "unique_ids": len(seen), "validated_candidates": valid_rows,
        "scores_within_bound": sum(row["status"] == "PASS" for row in rows),
        "failed_rows": sum(row["status"] != "PASS" for row in rows),
        "skipped_rows": 0,
    }
    if physical_rows != expected:
        report["errors"].append(f"expected {expected} rows, found {physical_rows}")
    if valid_rows != expected or len(seen) != expected:
        report["errors"].append("candidate/id completeness check failed")
    if any(row["status"] != "PASS" for row in rows):
        report["errors"].append("one or more feature rows failed")


def run_audit(features: Path | str, model_path: Path | str,
              expected_count: int) -> dict[str, Any]:
    """Return a report even on rejected input; callers must inspect status."""
    report: dict[str, Any] = {
        "schema_version": 1, "rule_id": RULE_ID, "status": "FAIL",
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "scope": "same-model saved-score engineering check only",
        "not_certified": ["rank stability", "search completeness", "different-model review",
                          "plaintext truth", "target authorization"],
        "saved_scores_preserved": True, "rows_reordered": False,
        "production_model_pin": {"sha256": MODEL_SHA256, "order": MODEL_ORDER,
                                 "header_hex": MODEL_HEADER.hex(), "size_bytes": MODEL_SIZE},
        "numerical_rule": {
            "float32_unit_roundoff": "2^-24", "float64_unit_roundoff": "2^-53",
            "gamma": "gamma_n(u) = n*u/(1-n*u)",
            "tail_bound": "E32 = sum_s gamma_(n_tail_s)(2^-24) * sum_abs(tail_s)",
            "pipeline_bound": "E64 = gamma_8(2^-53) * (sum_abs(all_terms) + E32)",
            "acceptance": "abs(saved - scalar) <= (E32 + E64)/(97+lag) + abs(scalar-exact_score)",
            "reference": "math.fsum of independently looked-up per-stream terms, then division",
            "bound_arithmetic": "exact Fraction arithmetic; displayed bounds rounded upward",
            "assumptions": "IEEE round-to-nearest binary32/binary64 with gradual underflow; finite sums",
        },
        "runtime": {"python": sys.version, "byteorder": sys.byteorder,
                    "implementation": sys.implementation.name},
        "counts": {"expected_rows": expected_count, "physical_rows": 0,
                   "unique_ids": 0, "validated_candidates": 0,
                   "scores_within_bound": 0, "failed_rows": 0, "skipped_rows": 0},
        "rows": [], "errors": [],
    }
    try:
        if type(expected_count) is not int or expected_count < 1:
            raise AuditError("expected-count must be a positive integer")
        _ieee_platform()
        report["sources"] = _source_receipts()
        with open_pinned_model(model_path) as model:
            report["model"] = model.receipt
            _audit_features(Path(features), model, expected_count, report)
            model.assert_unchanged()
        if not report["errors"]:
            report["status"] = "PASS"
    except (AuditError, OSError, ValueError, OverflowError, RuntimeError) as exc:
        report["errors"].append(f"{type(exc).__name__}: {exc}")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--features", required=True, type=Path)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--expected-count", required=True, type=int)
    args = parser.parse_args(argv)
    # Fail before model/features access if the requested report would overwrite
    # any path (including a symlink).  Exclusive create below also closes races.
    if os.path.lexists(args.report):
        failure = {"status": "FAIL", "rule_id": RULE_ID,
                   "errors": ["refusing to overwrite an existing report path"]}
        print(json.dumps(failure, sort_keys=True), file=sys.stderr)
        return 2
    report = run_audit(args.features, args.model, args.expected_count)
    report["command"] = [str(Path(__file__).resolve())] + (
        list(argv) if argv is not None else sys.argv[1:])
    try:
        with args.report.open("x", encoding="utf-8") as output:
            json.dump(report, output, sort_keys=True, indent=2, allow_nan=False)
            output.write("\n")
    except OSError as exc:
        report["status"] = "FAIL"
        report["errors"].append(f"cannot exclusively create report: {exc}")
        print(json.dumps(report, sort_keys=True, allow_nan=False), file=sys.stderr)
        return 2
    print(f"{report['status']}: {report['counts']['scores_within_bound']}/"
          f"{args.expected_count} saved scores within the fixed bound; report {args.report}",
          file=sys.stderr)
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
