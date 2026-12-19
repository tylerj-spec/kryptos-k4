#!/usr/bin/env python3
"""DRAFT P35 preparation/verification, restricted to declared synthetic fixtures.

No solver launch, network request, K4 loader, Git mutation or automatic language
judgment. Commands refuse overwrites. Adoption requires an independent review.
"""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import secrets
import shutil
import struct
import string
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p35_reference as R

SCOPE = "SYNTHETIC_ONLY_DRAFT"
MENU = "p33-dev-menu-2"
PROTOCOL_SHA = "800da4887114ec2e2b0cbaf694d8dd04d62f5acd5c5bf16bc56bde4ae05b6c50"
PATHS_SHA = "be2e9613c1fc702f1db6da9f90b0e50ff6f66fd0ef0b2b7d1849ebe41f93f9d8"
CAL_SHA = "bb1a21d713659fe0d4d00e06d077974f53f88fa769e0cca27591cb9ec431d69b"
MODEL_SHA = "b1a2a3c777dafd6eadc277ee50eb988858253a7843fedfc6903700c61a92a85a"
WRAPPER_SHA = "95f08289573427e1927336854eaac664931bcf5aeadd518d0bbd2e171cf5b2e7"
CANONICAL_SOURCE_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
SEED = bytes.fromhex("11031d06cf6082883401056745b2bce75e4bf28e886955407a9320160bbf9d59")
BUDGET = {"max_wall_seconds": 7200, "max_cpu_seconds": 21600, "max_ram_mb": 12288}
ROLES = {"inputs", "features", "answers", "verified", "resources", "custody_commitment",
         "custody_check", "review_roster", "solver_log", "features_log"}
COMMITMENT_FIELDS = {"scope", "schema", "null_seed_sha256", "placement_seed_sha256",
                     "private_custody_sha256", "inputs_sha256", "n", "reveal_after"}
INITIAL_INSTRUCTIONS = (
    "Judge each complete 97-letter string on its own. Record PASS, FAIL or NOT_ESTABLISHED, "
    "with reasons. A PASS needs one coherent reading covering every letter. Add only word "
    "spacing, punctuation and case; never repair, discard, replace or reorder letters. "
    "Record all unexplained positions, your identity and version, prior exposure and any "
    "recognized source. Do not seek outside clues or infer a topic. Freeze these judgments "
    "before receiving block boundaries."
)
BLOCK_INSTRUCTIONS = (
    "Keep your frozen whole-text segmentation unchanged. Check every supplied lag block, "
    "including the final partial block, against that same whole reading. Words may cross "
    "boundaries. Record unexplained-character counts for every block. Uphold PASS only if "
    "the original reading explains every character; do not promote a prior failure or "
    "uncertainty. Record PASS, FAIL or NOT_ESTABLISHED and reasons."
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def parse(data):
    def pairs(xs):
        out = {}
        for k, v in xs:
            R.require(k not in out, "duplicate JSON key")
            out[k] = v
        return out
    return json.loads(data, object_pairs_hook=pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def read(path):
    return parse(Path(path).read_bytes())


def write_new(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(encode(obj))


def scope(obj):
    R.require(obj.get("scope") == SCOPE, "only declared synthetic draft fixtures are supported")


def synthetic_ct(value):
    R.letters(value, 97)
    # Defense against accidentally copying the already-pinned target file into
    # a fixture. This is a hash comparison, not target loading or decoding.
    for ending in ("", "\n", "\r\n"):
        R.require(digest((value + ending).encode("ascii")) != CANONICAL_SOURCE_SHA,
                  "canonical target refused in draft synthetic tooling")
    return value


def safe_path(root, relative):
    p = PurePosixPath(relative)
    R.require(isinstance(relative, str) and not p.is_absolute() and bool(p.parts)
              and all(x not in {".", ".."} for x in p.parts) and "\\" not in relative,
              "unsafe relative path")
    root = Path(root).resolve()
    out = root
    for piece in p.parts:
        out /= piece
        R.require(not out.is_symlink(), "symlink refused")
    out.resolve().relative_to(root)
    return out


class HashStream:
    def __init__(self, domain, index=None, *, seed=SEED):
        R.require(isinstance(seed, bytes) and len(seed) == 32, "stream seed must be 32 bytes")
        if domain == b"/placement/":
            R.require(seed != SEED, "public null seed must not determine private placement")
        self.prefix = seed + domain + (struct.pack(">I", index) if index is not None else b"")
        self.counter = 0
        self.words = []

    def word(self):
        if not self.words:
            block = hashlib.sha256(self.prefix + struct.pack(">Q", self.counter)).digest()
            self.counter += 1
            self.words = list(struct.unpack(">4Q", block))
        return self.words.pop(0)

    def below(self, n):
        R.require(type(n) is int and 1 <= n <= 2**64, "invalid sampling bound")
        limit = (2**64 // n) * n
        while True:
            x = self.word()
            if x < limit:
                return x % n


def permutation(n, stream):
    out = list(range(n))
    for j in range(n - 1, 0, -1):
        k = stream.below(j + 1)
        out[j], out[k] = out[k], out[j]
    return out


def prepared_records(ciphertext, placement_seed):
    synthetic_ct(ciphertext)
    perms = [list(range(97))] + [permutation(97, HashStream(b"/null/", i)) for i in range(1, 201)]
    order = permutation(201, HashStream(b"/placement/", seed=placement_seed))
    challenges, mapping = [], []
    for i, source in enumerate(order):
        cid = f"X{i:03d}"
        challenges.append({"id": cid, "ciphertext": "".join(ciphertext[j] for j in perms[source])})
        mapping.append({"id": cid, "role": "synthetic_source" if source == 0 else "null",
                        "null_index": source, "permutation": perms[source]})
    return ({"scope": SCOPE, "menu": MENU, "challenges": challenges},
            {"scope": SCOPE, "null_seed_hex": SEED.hex(), "mapping": mapping})


def custody_records(ciphertext, placement_seed, source_sha, provenance):
    ch, mapping = prepared_records(ciphertext, placement_seed)
    private = {"scope": SCOPE, "schema": "p35-draft-private-custody-v2",
               "placement_seed_hex": placement_seed.hex(), "mapping": mapping,
               "source_file_sha256": source_sha, "normalized_source_sha256": digest(ciphertext.encode("ascii")),
               "synthetic_provenance": provenance}
    commitment = {"scope": SCOPE, "schema": "p35-draft-custody-commitment-v2",
                  "null_seed_sha256": digest(SEED), "placement_seed_sha256": digest(placement_seed),
                  "private_custody_sha256": digest(encode(private)), "inputs_sha256": digest(encode(ch)),
                  "n": 201, "reveal_after": "WHOLE_TEXT_AND_LAG_BLOCKS_MERGED"}
    validate_private_custody(ch, private, commitment)
    return ch, private, commitment


def private_destination(private_out, public_out):
    private, public = Path(private_out).absolute(), Path(public_out).resolve()
    for ancestor in (private, *private.parents):
        R.require(not ancestor.is_symlink(), "private custody path may not use symlinks")
        R.require(not (ancestor / ".git").exists(), "private custody must remain outside a Git checkout")
    resolved = private.resolve()
    R.require(resolved != public and public not in resolved.parents and resolved not in public.parents,
              "private custody must be separate from the public output tree")
    return resolved


def prepare(source, out, private_out):
    data = read(source)
    scope(data)
    R.require(data.get("synthetic_provenance"), "synthetic provenance is required")
    private_out = private_destination(private_out, out)
    # One fresh secret draw before any solver execution or output inspection.
    placement_seed = secrets.token_bytes(32)
    ch, private, commitment = custody_records(data["ciphertext"], placement_seed,
                                              file_sha(source), data["synthetic_provenance"])
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    private_out.mkdir(mode=0o700, parents=True, exist_ok=False)
    write_new(out / "solver_inputs/challenges.json", ch)
    write_new(private_out / "custody.json", private)
    (private_out / "custody.json").chmod(0o600)
    write_new(out / "custody_commitment.json", commitment)
    write_new(out / "preparation_receipt.json", {
        "scope": SCOPE, "challenges_sha256": digest(encode(ch)),
        "custody_commitment_sha256": digest(encode(commitment)),
        "n": 201, "solver_executed": False,
        "custody_commit_not_yet_merged": True})


def indexed(rows, expected=None):
    R.require(isinstance(rows, list), "records must be a list")
    result = {}
    for row in rows:
        cid = row.get("id")
        R.require(isinstance(cid, str) and cid not in result, "duplicate/invalid ID")
        result[cid] = row
    if expected is not None:
        R.require(set(result) == set(expected), "missing or extra IDs")
    return result


def validate_inputs(inputs):
    scope(inputs)
    R.require(set(inputs) == {"scope", "menu", "challenges"}, "extra top-level solver-input field")
    R.require(inputs.get("menu") == MENU, "wrong frozen menu")
    byid = indexed(inputs["challenges"], {f"X{i:03d}" for i in range(201)})
    for row in byid.values():
        R.require(set(row) == {"id", "ciphertext"}, "extra solver-input field")
        synthetic_ct(row["ciphertext"])
    return byid


def validate_mapping(inputs, mapping, placement_seed):
    validate_inputs(inputs)
    scope(mapping)
    rows = indexed(mapping["mapping"], {r["id"] for r in inputs["challenges"]})
    originals = [r["id"] for r in rows.values() if r["role"] == "synthetic_source"]
    R.require(len(originals) == 1, "mapping must identify exactly one synthetic source")
    ch, expected = prepared_records(indexed(inputs["challenges"])[originals[0]]["ciphertext"], placement_seed)
    R.require(ch == inputs and expected == mapping, "shuffle/placement mapping changed")
    return originals[0]


def validate_commitment(commitment, inputs_raw):
    scope(commitment)
    R.require(set(commitment) == COMMITMENT_FIELDS, "commitment contains private or unregistered fields")
    R.require(commitment["schema"] == "p35-draft-custody-commitment-v2" and commitment["n"] == 201,
              "invalid custody commitment schema/count")
    R.require(commitment["null_seed_sha256"] == digest(SEED) and
              commitment["inputs_sha256"] == digest(inputs_raw), "custody/input/null-seed commitment changed")
    for key in ("placement_seed_sha256", "private_custody_sha256"):
        R.require(isinstance(commitment[key], str) and re.fullmatch(r"[0-9a-f]{64}", commitment[key]),
                  "invalid custody digest")
    R.require(commitment["reveal_after"] == "WHOLE_TEXT_AND_LAG_BLOCKS_MERGED", "premature custody release rule")


def validate_private_custody(inputs, private, commitment):
    validate_inputs(inputs)
    validate_commitment(commitment, encode(inputs))
    scope(private)
    R.require(set(private) == {"scope", "schema", "placement_seed_hex", "mapping", "source_file_sha256",
                              "normalized_source_sha256", "synthetic_provenance"} and
              private["schema"] == "p35-draft-private-custody-v2", "invalid private custody schema")
    R.require(digest(encode(private)) == commitment["private_custody_sha256"], "private custody reveal mismatch")
    seed = bytes.fromhex(private["placement_seed_hex"])
    R.require(digest(seed) == commitment["placement_seed_sha256"], "placement seed reveal mismatch")
    source_id = validate_mapping(inputs, private["mapping"], seed)
    source = indexed(inputs["challenges"])[source_id]["ciphertext"]
    R.require(private["normalized_source_sha256"] == digest(source.encode("ascii")), "source identity changed")
    R.require(re.fullmatch(r"[0-9a-f]{64}", private["source_file_sha256"]) and
              isinstance(private["synthetic_provenance"], str) and bool(private["synthetic_provenance"]),
              "missing private source provenance")
    return source_id


def copy_pinned_files(source, dest, pins):
    # Validate all source paths/hashes before producing an executable-looking bundle.
    for name, sha in pins.items():
        p = safe_path(source, name)
        R.require(p.is_file() and file_sha(p) == sha, "source pin mismatch: " + name)
    for name, sha in pins.items():
        target = safe_path(dest, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        R.require(not target.exists(), "refusing overwrite")
        shutil.copyfile(safe_path(source, name), target)
        R.require(file_sha(target) == sha, "copied source changed")
        target.chmod(0o444)


def stage(source, prepared, model, out):
    source, prepared, out = Path(source), Path(prepared), Path(out)
    protocol = safe_path(source, "audit/p33/PROTOCOL.sha256").read_bytes()
    R.require(digest(protocol) == PROTOCOL_SHA, "protocol digest mismatch")
    pins = {}
    for line in protocol.decode("ascii").splitlines():
        sha, name = line.split(maxsplit=1)
        name = name.lstrip("*")
        R.require(name not in pins and re.fullmatch(r"[0-9a-f]{64}", sha), "invalid protocol row")
        pins[name] = sha
    R.require(len(pins) == 21, "changed protocol count")
    pins["audit/p33/PROTOCOL.sha256"] = PROTOCOL_SHA
    R.require(digest(("\n".join(sorted(pins)) + "\n").encode("ascii")) == PATHS_SHA,
              "source path allowlist changed")
    ch_path = prepared / "solver_inputs/challenges.json"
    inputs = read(ch_path)
    validate_inputs(inputs)
    validate_commitment(read(prepared / "custody_commitment.json"), ch_path.read_bytes())
    R.require(not Path(model).is_symlink() and file_sha(model) == MODEL_SHA, "model mismatch")
    R.require(file_sha(safe_path(source, "audit/run_bounded_agg.py")) == WRAPPER_SHA, "wrapper mismatch")
    out.mkdir(parents=True, exist_ok=False)
    copy_pinned_files(source, out / "source", pins)
    copy_pinned_files(source, out / "monitor", {"audit/run_bounded_agg.py": WRAPPER_SHA})
    write_new(out / "inputs/challenges.json", inputs)
    write_new(out / "inputs/resources.json", {"scope": SCOPE, "resource_budget": BUDGET})
    # The model is an explicitly recorded separate read-only mount, not a
    # symlink and not an unbounded 1.3GB copy made by a routine preparation step.
    write_new(out / "STAGING_RECEIPT.json", {
        "scope": SCOPE, "source_pins": pins, "path_list_sha256": PATHS_SHA,
        "model_mount_source": str(Path(model).resolve()), "model_sha256": MODEL_SHA,
        "inputs_sha256": file_sha(out / "inputs/challenges.json"),
        "resources_sha256": file_sha(out / "inputs/resources.json"),
        "image_digest": None, "execution_ready": False, "solver_executed": False,
        "reason": "No runtime image or OS-isolation proof supplied; independent adoption required."})


def validate_resources(log):
    R.require(log.get("status") == "COMPLETE" and log.get("exit_code") == 0, "incomplete resource log")
    R.require(log.get("budget") == BUDGET, "changed resource budget")
    for name, budget_name in (("wall_seconds", "max_wall_seconds"), ("cpu_seconds", "max_cpu_seconds"),
                              ("aggregate_peak_rss_mb", "max_ram_mb")):
        value = R.number(log.get(name))
        R.require(0 <= value <= BUDGET[budget_name], "resource cap exceeded")
    R.require(log.get("wrapper") == "audit/run_bounded_agg.py", "unregistered monitor")
    R.require("aggregate" in log.get("semantics", "").lower(), "missing aggregate accounting")


def verify_records(inputs, features, answers, cal):
    cb = validate_inputs(inputs)
    fb = indexed(features, cb)
    ab = indexed(answers["answers"], cb)
    R.require(answers.get("solver") == "p33-solver-v2" and answers.get("schema") == "p33-answers-v1"
              and answers.get("c_star") == .5, "changed solver/answer schema/c*")
    primaries, auxiliaries = [], []
    for cid in sorted(cb):
        row = fb[cid]
        R.require(set(row["secs"]) == R.FEATURE_NAMES, "incomplete timing menu")
        times = [R.number(t) for t in row["secs"].values()]
        R.require(all(t >= 0 for t in times) and sum(times) <= 300, "per-case reported CPU cap exceeded")
        expected = R.classifier_reference(row, cal)
        R.require(ab[cid] == expected, "saved answer disagrees with frozen classifier")
        for name in sorted(row["cands"]):
            candidate = row["cands"][name]
            family = {"D1W": "D1", "D1O": "D1", "D4O": "D4"}.get(name, name)
            R.require(candidate["family"] == family, "feature-family mismatch")
            ct, witness = R.forward_witness(candidate, cb[cid]["ciphertext"])
            if name == "O3":
                # Never select by classifier label, confidence, readability or clues.
                primaries.append({"id": cid, "candidate": copy.deepcopy(candidate),
                                  "witness": witness, "ciphertext_sha256": digest(ct.encode("ascii")),
                                  "plaintext_sha256": digest(candidate["plaintext"].encode("ascii")),
                                  "primer_sha256": digest(candidate["claim"]["primer"].encode("ascii")),
                                  "literal_alphabet": R.alpha(candidate["claim"]["alphabet"]),
                                  "equation_version": "p35-scalar-witness-v1",
                                  "selection_record": "unchanged features.jsonl cands.O3; no re-ranking",
                                  "label": expected["family"], "confidence": expected["confidence"],
                                  "o3_confident": expected["family"] == "O3" and expected["confidence"] >= .5})
            else:
                auxiliaries.append({"id": cid, "feature": name, "positions_verified": 97,
                                    "reencrypted": ct, "witness_sha256": digest(encode(witness))})
    return {"scope": SCOPE, "primaries": primaries, "auxiliary_witnesses": auxiliaries,
            "n": len(primaries), "all_witnesses_valid": True, "independent_review_claimed": False}


def verify_outputs(inputs_path, output_dir, cal_path, report_path):
    output_dir = Path(output_dir)
    raw_inputs = Path(inputs_path).read_bytes()
    raw_features = (output_dir / "features.jsonl").read_bytes()
    answers = read(output_dir / "answers.json")
    cal_raw = Path(cal_path).read_bytes()
    R.require(digest(cal_raw) == CAL_SHA, "calibration pin mismatch")
    for field, expected in (("challenges_sha256", digest(raw_inputs)), ("features_sha256", digest(raw_features)),
                            ("cal_sha256", CAL_SHA), ("protocol_sha256", PROTOCOL_SHA)):
        R.require(answers.get(field) == expected, "answer provenance mismatch: " + field)
    rows = [parse(line) for line in raw_features.splitlines() if line.strip()]
    report = verify_records(parse(raw_inputs), rows, answers, parse(cal_raw))
    report["inputs_sha256"] = digest(raw_inputs)
    report["features_sha256"] = digest(raw_features)
    report["answers_sha256"] = file_sha(output_dir / "answers.json")
    write_new(report_path, report)


def implementation_hashes():
    here = Path(__file__).resolve().parent
    return {p: file_sha(here / p) for p in ("p35_pipeline.py", "p35_reference.py")}


def create_freeze(root, roles_path, out):
    roles = read(roles_path)
    R.require(set(roles) == ROLES, "incomplete freeze roles")
    files = {role: {"path": rel, "sha256": file_sha(safe_path(root, rel))} for role, rel in roles.items()}
    inputs_raw = safe_path(root, roles["inputs"]).read_bytes()
    validate_inputs(parse(inputs_raw))
    commitment_raw = safe_path(root, roles["custody_commitment"]).read_bytes()
    validate_commitment(parse(commitment_raw), inputs_raw)
    validate_custody_check(read(safe_path(root, roles["custody_check"])), commitment_raw)
    validate_review_roster(read(safe_path(root, roles["review_roster"])))
    verified = read(safe_path(root, roles["verified"]))
    scope(verified)
    R.require(verified.get("n") == 201 and verified.get("all_witnesses_valid") is True, "unverified outputs")
    for field, role in (("inputs_sha256", "inputs"), ("features_sha256", "features"), ("answers_sha256", "answers")):
        R.require(verified.get(field) == files[role]["sha256"], "verified report/file mismatch")
    validate_resources(read(safe_path(root, roles["resources"])))
    write_new(out, {"scope": SCOPE, "schema": "p35-draft-output-freeze-v2", "files": files,
                    "implementation_sha256": implementation_hashes(), "source_protocol_sha256": PROTOCOL_SHA,
                    "git_commit_created": False, "merge_verified": False})


class GitReader:
    """Read-only local evidence. It does not authenticate GitHub's live state.

    A separate reviewer must obtain the expected main SHA from the connector,
    update the tracking ref and supply it. No fetch or mutation occurs here.
    """
    def __init__(self, root, expected_main):
        self.root = str(Path(root).resolve())
        self.check_sha(expected_main)
        self.main = expected_main
        actual = self.run("rev-parse", "refs/remotes/origin/main").decode().strip()
        R.require(actual == expected_main, "tracking main differs from supplied independently checked SHA")

    @staticmethod
    def check_sha(sha):
        R.require(isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40}", sha), "full commit SHA required")

    def run(self, *args):
        proc = subprocess.run(["git", "-C", self.root, *args], capture_output=True)
        R.require(proc.returncode == 0, "read-only Git evidence check failed")
        return proc.stdout

    def ancestor(self, older, newer):
        self.check_sha(older)
        self.check_sha(newer)
        self.run("merge-base", "--is-ancestor", older, newer)

    def read_at(self, commit, rel):
        self.check_sha(commit)
        safe_path(self.root, rel)
        return self.run("show", f"{commit}:{rel}")

    def absent_in_history(self, rel, through_commit):
        """Check the declared reveal path, not arbitrary files or external leaks."""
        self.check_sha(through_commit)
        safe_path(self.root, rel)
        found = self.run("rev-list", "--max-count=1", through_commit, "--", rel)
        R.require(not found.strip(), "custody reveal path was published before block reviews froze")


def custody_commit_check(reader, commit, path, inputs_raw):
    """Read-only pre-start hook. It neither starts a worker nor proves a start time.

    The adopted, reviewed launcher must invoke this before starting its solver;
    the current draft intentionally has no execution/admission launcher.
    """
    reader.ancestor(commit, reader.main)
    raw = reader.read_at(commit, path)
    validate_commitment(parse(raw), inputs_raw)
    return {"scope": SCOPE, "schema": "p35-draft-custody-check-v2", "custody_commit": commit,
            "custody_path": path, "commitment_sha256": digest(raw),
            "main_seen_at_check": reader.main, "solver_launched_by_this_check": False,
            "execution_chronology_proven": False}


def validate_custody_check(check, commitment_raw):
    scope(check)
    R.require(set(check) == {"scope", "schema", "custody_commit", "custody_path", "commitment_sha256",
                             "main_seen_at_check", "solver_launched_by_this_check", "execution_chronology_proven"},
              "invalid custody check fields")
    R.require(check["schema"] == "p35-draft-custody-check-v2" and
              check["commitment_sha256"] == digest(commitment_raw), "custody pre-start check mismatch")
    for key in ("custody_commit", "main_seen_at_check"):
        GitReader.check_sha(check[key])
    R.require(check["solver_launched_by_this_check"] is False and check["execution_chronology_proven"] is False,
              "draft check must not claim an execution or proved execution chronology")


def checked_freeze(reader, freeze_commit, manifest_path, whole_commit, whole_path, review_commit, review_path):
    # Order is enforced before any clue-file loader can be called.
    reader.ancestor(freeze_commit, reader.main)
    R.require(len({freeze_commit, whole_commit, review_commit}) == 3,
              "output freeze, whole-text reviews and block reviews need distinct ordered commits")
    reader.ancestor(freeze_commit, whole_commit)
    reader.ancestor(whole_commit, review_commit)
    reader.ancestor(whole_commit, reader.main)
    reader.ancestor(review_commit, reader.main)
    manifest = parse(reader.read_at(freeze_commit, manifest_path))
    scope(manifest)
    R.require(manifest.get("schema") == "p35-draft-output-freeze-v2", "invalid freeze schema")
    R.require(manifest.get("implementation_sha256") == implementation_hashes(), "evaluation implementation changed")
    R.require(manifest.get("source_protocol_sha256") == PROTOCOL_SHA, "changed source protocol")
    R.require(set(manifest["files"]) == ROLES, "incomplete frozen files")
    blobs = {}
    for role, item in manifest["files"].items():
        blob = reader.read_at(freeze_commit, item["path"])
        R.require(digest(blob) == item["sha256"], "frozen artifact hash mismatch")
        blobs[role] = blob
    validate_commitment(parse(blobs["custody_commitment"]), blobs["inputs"])
    check = parse(blobs["custody_check"])
    validate_custody_check(check, blobs["custody_commitment"])
    R.require(check["custody_commit"] != freeze_commit and check["main_seen_at_check"] != freeze_commit,
              "custody commitment/check must precede the output freeze")
    reader.ancestor(check["custody_commit"], check["main_seen_at_check"])
    reader.ancestor(check["main_seen_at_check"], freeze_commit)
    original_commitment = reader.read_at(check["custody_commit"], check["custody_path"])
    R.require(original_commitment == blobs["custody_commitment"], "public custody commitment changed after pre-start check")
    whole_raw = reader.read_at(whole_commit, whole_path)
    whole = parse(whole_raw)
    scope(whole)
    R.require(whole.get("phase") == "WHOLE_TEXT" and whole.get("instructions_sha256") ==
              digest(INITIAL_INSTRUCTIONS.encode("utf-8")), "missing frozen initial review instructions")
    review = parse(reader.read_at(review_commit, review_path))
    scope(review)
    R.require(review.get("phase") == "LAG_BLOCKS" and review.get("instructions_sha256") ==
              digest(BLOCK_INSTRUCTIONS.encode("utf-8")), "missing frozen block review instructions")
    R.require(review.get("whole_text_commit") == whole_commit and
              review.get("whole_text_doc_sha256") == digest(whole_raw), "block reviews refer to different initial judgments")
    return blobs, whole, review


def checked_custody_reveal(reader, block_commit, reveal_commit, reveal_path, inputs, commitment_raw):
    R.require(reveal_commit != block_commit, "custody reveal must follow frozen block reviews")
    reader.ancestor(block_commit, reveal_commit)
    reader.ancestor(reveal_commit, reader.main)
    # A later re-copy of a previously public named reveal is not a valid late reveal.
    reader.absent_in_history(reveal_path, block_commit)
    reveal = parse(reader.read_at(reveal_commit, reveal_path))
    scope(reveal)
    R.require(set(reveal) == {"scope", "schema", "commitment_sha256", "private_custody"} and
              reveal["schema"] == "p35-draft-custody-reveal-v2", "invalid custody reveal schema")
    R.require(reveal["commitment_sha256"] == digest(commitment_raw), "reveal links to another commitment")
    return validate_private_custody(inputs, reveal["private_custody"], parse(commitment_raw))


def empirical_p(target, nulls):
    R.number(target)
    R.require(len(nulls) == 200, "exactly 200 nulls required")
    return (1 + sum(R.number(x) >= target for x in nulls)) / 201


def validate_review_roster(roster):
    scope(roster)
    R.require(set(roster) == {"scope", "schema", "builder", "reviewers"} and
              roster["schema"] == "p35-draft-review-roster-v1", "invalid global review roster")
    builder = roster["builder"]
    R.require(set(builder) == {"kind", "identity", "version"} and builder["kind"] in {"model", "person"} and
              all(isinstance(builder[k], str) and bool(builder[k].strip()) for k in ("identity", "version")),
              "builder identity/version missing")
    rs = roster["reviewers"]
    R.require(isinstance(rs, list) and len(rs) == 2 and len({r["reviewer_id"] for r in rs}) == 2,
              "one global roster of two distinct designated reviewers required")
    for r in rs:
        R.require(set(r) == {"reviewer_id", "reviewer_version", "reviewer_kind", "reviewer_identity",
                             "different_from_builder", "independence_basis"}, "invalid reviewer roster fields")
        R.require(r["reviewer_kind"] in {"model", "person"} and type(r["different_from_builder"]) is bool and
                  all(isinstance(r[k], str) and bool(r[k].strip()) for k in
                      ("reviewer_id", "reviewer_version", "reviewer_identity", "independence_basis")),
                  "reviewer identity/version/basis missing")
        if r["different_from_builder"]:
            R.require((r["reviewer_kind"], r["reviewer_identity"].strip().casefold()) !=
                      (builder["kind"], builder["identity"].strip().casefold()),
                      "another agent/version of the same declared model/person is not independent")
    R.require(len({(r["reviewer_kind"], r["reviewer_identity"].strip().casefold()) for r in rs}) == 2,
              "subsidiary agents or versions of the same declared model/person count as one reviewer")
    R.require(any(r["different_from_builder"] for r in rs), "no different-model/person reviewer designated")
    return {r["reviewer_id"]: r for r in rs}


def initial_review_packet(verified, roster):
    """Only raw opaque-ID strings and fixed instructions; no map, scores or keys."""
    scope(verified)
    validate_review_roster(roster)
    ps = indexed(verified["primaries"], {f"X{i:03d}" for i in range(201)})
    return {"scope": SCOPE, "phase": "WHOLE_TEXT", "instructions": INITIAL_INSTRUCTIONS,
            "instructions_sha256": digest(INITIAL_INSTRUCTIONS.encode("utf-8")),
            "roster_sha256": digest(encode(roster)),
            "records": [{"id": cid, "plaintext": R.letters(ps[cid]["candidate"]["plaintext"], 97)}
                        for cid in sorted(ps)]}


def review_passes(initial, record, primary, roster):
    designated = validate_review_roster(roster)
    rs = initial.get("reviews")
    R.require(isinstance(rs, list) and len(rs) == 2, "two designated reviews required")
    R.require(len({r["reviewer_id"] for r in rs}) == 2, "reviewer identities duplicated")
    R.require(any(r.get("different_from_builder") is True for r in rs), "missing independence attestation")
    R.require({r["reviewer_id"] for r in rs} == set(designated), "case does not use the frozen global roster")
    final = record.get("reviews")
    R.require(isinstance(final, list) and len(final) == 2 and
              len({r["reviewer_id"] for r in final}) == 2 and
              {r["reviewer_id"] for r in final} == {r["reviewer_id"] for r in rs},
              "block reviewers must be the same two designated reviewers")
    by_reviewer = {r["reviewer_id"]: r for r in final}
    pt = primary["candidate"]["plaintext"]
    lag = primary["candidate"]["claim"]["lag"]
    expected = [[i, min(i + lag, 97)] for i in range(0, 97, lag)]
    passes = []
    for r in rs:
        f = by_reviewer[r["reviewer_id"]]
        designation = designated[r["reviewer_id"]]
        R.require(r.get("reviewer_version") == designation["reviewer_version"] and
                  r.get("different_from_builder") == designation["different_from_builder"],
                  "case reviewer differs from frozen roster")
        R.require(isinstance(r.get("reviewer_version"), str) and bool(r["reviewer_version"]) and
                  f.get("reviewer_version") == r["reviewer_version"], "reviewer version missing or changed")
        R.require(isinstance(r.get("prior_exposure"), str) and type(r.get("target_recognized")) is bool,
                  "reviewer exposure disclosure missing")
        R.require(r["verdict"] in {"PASS", "FAIL", "NOT_ESTABLISHED"}, "invalid review verdict")
        R.require(f["verdict"] in {"PASS", "FAIL", "NOT_ESTABLISHED"}, "invalid block verdict")
        R.require(all(isinstance(x.get("reason"), str) and bool(x["reason"].strip()) for x in (r, f)),
                  "review reasons missing")
        if r["verdict"] == "PASS":
            R.require(isinstance(r.get("segmentation"), str), "missing full reading")
            allowed = set(R.AZ + R.AZ.lower() + string.punctuation + " \t\r\n")
            R.require(set(r["segmentation"]) <= allowed, "reading may add only ASCII spacing/punctuation/case")
            retained = "".join(c for c in r["segmentation"].upper() if c in R.AZ)
            R.require(retained == pt, "reading repairs or omits letters")
            R.require(r.get("unexplained_positions") == [], "unexplained span in passing review")
        if f["verdict"] == "PASS":
            R.require(r["verdict"] == "PASS", "cannot promote an initial failed or uncertain reading")
            R.require(f.get("segmentation") == r.get("segmentation"), "block review changes the frozen reading")
            R.require(f.get("lag_blocks") == expected, "incomplete lag-block coverage")
            R.require(f.get("unexplained_counts") == [0] * len(expected), "unexplained block characters")
        passes.append(r["verdict"] == f["verdict"] == "PASS")
    return all(passes)


def evaluate_after_freeze(reader, freeze_commit, manifest_path, whole_commit, whole_path,
                          review_commit, review_path, reveal_commit, reveal_path, clue_loader):
    blobs, whole, review = checked_freeze(reader, freeze_commit, manifest_path, whole_commit, whole_path,
                                          review_commit, review_path)
    inputs = parse(blobs["inputs"])
    verified = parse(blobs["verified"])
    scope(verified)
    cb = validate_inputs(inputs)
    cal_raw = reader.read_at(freeze_commit, "audit/p33/solver/CAL.json")
    R.require(digest(cal_raw) == CAL_SHA, "frozen calibration pin mismatch")
    answers = parse(blobs["answers"])
    for field, expected in (("challenges_sha256", digest(blobs["inputs"])),
                            ("features_sha256", digest(blobs["features"])),
                            ("cal_sha256", CAL_SHA), ("protocol_sha256", PROTOCOL_SHA)):
        R.require(answers.get(field) == expected, "frozen answer provenance mismatch")
    for field, role in (("inputs_sha256", "inputs"), ("features_sha256", "features"), ("answers_sha256", "answers")):
        R.require(verified.get(field) == digest(blobs[role]), "verified/frozen artifact mismatch")
    features = [parse(line) for line in blobs["features"].splitlines() if line.strip()]
    replayed = verify_records(inputs, features, answers, parse(cal_raw))
    for key, value in replayed.items():
        R.require(verified.get(key) == value, "verified record changed or winner substituted")
    primaries = indexed(verified["primaries"], cb)
    R.require(verified.get("all_witnesses_valid") is True, "missing witness verification")
    validate_resources(parse(blobs["resources"]))
    reviews = indexed(review["records"], cb)
    whole_reviews = indexed(whole["records"], cb)
    roster = parse(blobs["review_roster"])
    validate_review_roster(roster)
    R.require(whole.get("roster_sha256") == review.get("roster_sha256") == digest(blobs["review_roster"]),
              "review phases do not bind the frozen global roster")
    R.require(review.get("primary_record_sha256") == digest(blobs["verified"]), "reviews attach to different outputs")
    R.require(whole.get("primary_record_sha256") == digest(blobs["verified"]), "initial reviews attach to different outputs")
    readability = {}
    for cid, primary in primaries.items():
        R.forward_witness(primary["candidate"], cb[cid]["ciphertext"])
        readability[cid] = review_passes(whole_reviews[cid], reviews[cid], primary, roster)
    # No seed/map is loaded until both complete review phases have frozen.
    target_id = checked_custody_reveal(reader, review_commit, reveal_commit, reveal_path,
                                       inputs, blobs["custody_commitment"])
    # This is deliberately the first point at which known-letter data is read.
    clues = clue_loader()
    scope(clues)
    positions = clues["positions"]
    R.require(len(positions) == 24 and len({x[0] for x in positions}) == 24, "need 24 unique synthetic positions")
    for i, c in positions:
        R.require(type(i) is int and 0 <= i < 97, "invalid synthetic position")
        R.letters(c, 1)
    scores = {cid: R.number(p["candidate"]["lm6"]) for cid, p in primaries.items()}
    matches = {cid: sum(p["candidate"]["plaintext"][i] == c for i, c in positions) for cid, p in primaries.items()}
    null_ids = sorted(set(cb) - {target_id})
    p_score = empirical_p(scores[target_id], [scores[cid] for cid in null_ids])
    p_matches = empirical_p(matches[target_id], [matches[cid] for cid in null_ids])
    p = primaries[target_id]
    confident = p["label"] == "O3" and p["confidence"] >= .5
    candidate = confident and p_score <= .01 and readability[target_id] and matches[target_id] == 24
    return {"scope": SCOPE, "source_id": target_id, "n_nulls": 200, "p_score": p_score,
            "source_score": scores[target_id], "score_tail_count_ge": sum(scores[cid] >= scores[target_id] for cid in null_ids),
            "score_rank_strict": 1 + sum(scores[cid] > scores[target_id] for cid in null_ids),
            "label": p["label"], "confidence": p["confidence"],
            "matches": matches[target_id], "p_matches_secondary": p_matches,
            "o3_confident": confident, "whole_text_pass": readability[target_id],
            "synthetic_prospective_candidate": candidate, "K4_executed": False,
            "independent_review_claimed": False,
            "model_scores_recomputed": False,
            "null_records": [{"id": cid, "score": scores[cid], "matches": matches[cid],
                              "whole_text_pass": readability[cid], "label": primaries[cid]["label"],
                              "confidence": primaries[cid]["confidence"]} for cid in null_ids],
            "warning": "Synthetic draft logic only. Human readability and identity attestations are not authenticated by code."}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sp = ap.add_subparsers(dest="command", required=True)
    p = sp.add_parser("prepare")
    p.add_argument("--source", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--private-out", required=True)
    p = sp.add_parser("stage")
    for arg in ("source-root", "prepared", "model", "out"):
        p.add_argument("--" + arg, required=True)
    p = sp.add_parser("verify")
    for arg in ("inputs", "outputs", "calibration", "report"):
        p.add_argument("--" + arg, required=True)
    p = sp.add_parser("freeze")
    for arg in ("root", "roles", "out"):
        p.add_argument("--" + arg, required=True)
    p = sp.add_parser("check-custody-commit")
    for arg in ("root", "expected-main", "custody-commit", "custody-path", "inputs", "out"):
        p.add_argument("--" + arg, required=True)
    p = sp.add_parser("initial-review-packet")
    for arg in ("verified", "roster", "out"):
        p.add_argument("--" + arg, required=True)
    p = sp.add_parser("evaluate")
    for arg in ("root", "expected-main", "freeze-commit", "manifest", "whole-commit", "whole-reviews",
                "review-commit", "reviews", "reveal-commit", "custody-reveal", "synthetic-clues", "out"):
        p.add_argument("--" + arg, required=True)
    a = ap.parse_args()
    if a.command == "prepare":
        prepare(a.source, a.out, a.private_out)
    elif a.command == "stage":
        stage(a.source_root, a.prepared, a.model, a.out)
    elif a.command == "verify":
        verify_outputs(a.inputs, a.outputs, a.calibration, a.report)
    elif a.command == "freeze":
        create_freeze(a.root, a.roles, a.out)
    elif a.command == "initial-review-packet":
        write_new(a.out, initial_review_packet(read(a.verified), read(a.roster)))
    elif a.command == "check-custody-commit":
        reader = GitReader(a.root, a.expected_main)
        write_new(a.out, custody_commit_check(reader, a.custody_commit, a.custody_path, Path(a.inputs).read_bytes()))
    else:
        reader = GitReader(a.root, a.expected_main)
        result = evaluate_after_freeze(reader, a.freeze_commit, a.manifest, a.whole_commit,
                                       a.whole_reviews, a.review_commit, a.reviews, a.reveal_commit,
                                       a.custody_reveal, lambda: read(a.synthetic_clues))
        write_new(a.out, result)
    print("Completed synthetic draft preparation/check; no solver or K4 run launched.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError) as exc:
        print("DRAFT CHECK FAILED: " + str(exc), file=sys.stderr)
        sys.exit(1)
