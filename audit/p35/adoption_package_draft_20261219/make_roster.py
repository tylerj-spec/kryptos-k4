#!/usr/bin/env python3
"""Build the two p35-reader-access-v1 receipts and the p35-reader-roster-v1 from Tyler's reader-setup screenshots.

Step 1 (before commit):  make_roster.py receipts ROUND SHOT1 MODEL1 SHOT2 MODEL2 OUT_DIR
    copies each screenshot to OUT_DIR/READER_n_SETUP.<ext> and writes READER_n_ACCESS.json with operational_evidence
    left as {path, commit: "PENDING", sha256}. Commit the screenshots, then:
Step 2 (after commit):   make_roster.py roster OUT_DIR SCREENSHOT_COMMIT BUILDER_JSON
    fills each receipt's operational_evidence commit. Commit the receipts, then:
Step 3 (after commit):   make_roster.py finalize OUT_DIR RECEIPT_COMMIT BUILDER_JSON
    writes READER_ROSTER.json referencing the committed receipts.

The receipts state only what the screenshots show and what Tyler reports. Nothing is invented. A reader identity is the
model name shown in the chat.
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

# Tyler, 19 Dec 2026: both readers are Claude models in claude.ai incognito chats (no ChatGPT role remains).
PROVIDERS = {1: "claude.ai incognito chat, no project, tools off; packets pasted by Tyler",
             2: "claude.ai incognito chat, no project, tools off; packets pasted by Tyler"}
EXPOSURE = ("The model's training includes public Kryptos material, including the published K4 clue words. The chat had "
            "no project history, memory, tools, repository, ciphertext, scores, keys, custody or clue file.")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def receipts(rnd, shots, out):
    out.mkdir(parents=True, exist_ok=True)
    for n, (shot, model) in enumerate(shots, 1):
        dest = out / f"READER_{n}_SETUP{Path(shot).suffix.lower()}"
        shutil.copyfile(shot, dest)
        config = f"{PROVIDERS[n]}; model as shown: {model}"
        doc = {"schema": "p35-reader-access-v1", "reader_id": f"READER_{n}",
               "identity": {"kind": "model", "identity": model, "version": "as shown in the chat, 19 Dec 2026"},
               "context_mode": "fresh_no_history", "tools_attached": [],
               "repository_access": False, "browser_or_network_tools": False,
               "ciphertext_features_scores_keys_access": False, "custody_seed_or_map_access": False,
               "known_letter_access": False, "provider_or_delivery_mechanism": PROVIDERS[n],
               "delivery_configuration_sha256": hashlib.sha256(config.encode()).hexdigest(),
               "delivery_configuration_text": config, "prior_exposure_disclosure": EXPOSURE,
               "operational_evidence": {"path": f"{rnd}/readers/{dest.name}", "commit": "PENDING", "sha256": sha(dest)}}
        (out / f"READER_{n}_ACCESS.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")


def roster(out, commit, builder, final=False):
    builder = json.loads(Path(builder).read_text())
    reviewers = []
    for n in (1, 2):
        path = out / f"READER_{n}_ACCESS.json"
        doc = json.loads(path.read_text())
        if not final:
            doc["operational_evidence"]["commit"] = commit
            path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
            continue
        reviewers.append({"reader_id": doc["reader_id"], "identity": doc["identity"],
                          "independence_basis": ("Fresh tool-less incognito chat with no history; packets delivered by Tyler"
                                                 + ("; same model as the builder, but no shared context"
                                                    if doc["identity"]["identity"].casefold() == builder["identity"].casefold()
                                                    else "; a different model from the builder")),
                          "access_receipt": {"path": doc["operational_evidence"]["path"].rsplit("/", 1)[0] + "/" + path.name,
                                             "commit": commit, "sha256": sha(path)}})
    if final:
        (out / "READER_ROSTER.json").write_text(json.dumps({"schema": "p35-reader-roster-v1", "builder": builder,
                                                            "reviewers": reviewers}, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "receipts":
        receipts(sys.argv[2], [(sys.argv[3], sys.argv[4]), (sys.argv[5], sys.argv[6])], Path(sys.argv[7]))
    elif sys.argv[1] == "roster":
        roster(Path(sys.argv[2]), sys.argv[3], sys.argv[4])
    else:
        roster(Path(sys.argv[2]), sys.argv[3], sys.argv[4], final=True)
