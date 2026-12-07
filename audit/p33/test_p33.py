#!/usr/bin/env python3
"""P33 builder / evaluator / sealing tests (synthetic only; no network, no K4 input).

The pool is generated here from the registered word model, so the tests need no downloaded text.
  1. Determinism: the same development seed gives byte-identical outputs; another seed differs.
  2. Builder audit: on a large build every truth record re-encrypts exactly under the evaluator's independent ciphers,
     every family and condition occurs, every ciphertext has 97 letters A-Z.
  3. Sealed path: seal/unseal round trip, wrong seed refused, published file carries no truth field, the build's
     printed line carries no plaintext or document id.
  4. Commitments: altering one ciphertext, one truth field or the seed commitment is detected.
  5. Scoring: an oracle answer file scores 100% with valid witnesses; abstaining everywhere scores 0 with no confident
     errors; claiming D1 on every negative is counted as confidently false; the running-key pair rule.
  6. Independence: evaluate.py imports neither grammar.py nor builder.py.
  7. Mutation: a corrupted truth parameter is caught by the builder audit.
"""
import copy
import io
import json
import os
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import builder as B  # noqa: E402
import evaluate as E  # noqa: E402
import sealing as S  # noqa: E402

FAILS = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def synthetic_pool(tmp, n_docs=6, words_per_doc=4000):
    words = B.keyword_list()
    flat = [w for L in sorted(words) for w in words[L][:400]]
    rng = S.DRBG(S.dev_seed("P33_TEST_POOL"), "pool")
    d = Path(tmp) / "pool"
    d.mkdir()
    for k in range(n_docs):
        toks = []
        for i in range(words_per_doc):
            toks.append(flat[rng.randbelow(len(flat))].lower())
            if i % 12 == 11:
                toks[-1] += "."
        (d / f"doc{k}.txt").write_text(" ".join(toks))
    return d


def oracle_answers(truth):
    ans = []
    rec_fams = E.strata(truth["menu"])[0]
    for r in truth["truths"]:
        f = r["family"]
        if f in rec_fams:
            claim = E.truth_claim(r)
            if "plaintext_full" in r:
                claim["plaintext_full"] = r["plaintext_full"]
            ans.append({"id": r["id"], "family": f, "confidence": 1.0, "plaintext": r["plaintext"], "claim": claim,
                        "ranking": [f]})
        else:
            ans.append({"id": r["id"], "family": "OTHER" if f == "N3" else "ABSTAIN", "confidence": 0.0})
    return {"schema": "p33-answers-v1", "solver": "oracle", "answers": ans}


TH = {"top1": 0.8, "exact_within_top1": 0.5, "family_min_n": 5, "recoverable_min_n": 20, "negatives_min_n": 10,
      "max_confident_false": 1}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        pool = synthetic_pool(tmp)
        docs = B.load_pool(pool)
        counts = {f: 40 for f in B.FAMILIES}
        m1 = "p33-dev-menu-1"          # the checks below were written for menu 1; menu 2 is checked after them
        c1, t1 = B.build(S.dev_seed("P33_DEV_SEED_TEST"), docs, counts, "dev", "P33_DEV_SEED_TEST", m1)
        c2, t2 = B.build(S.dev_seed("P33_DEV_SEED_TEST"), docs, counts, "dev", "P33_DEV_SEED_TEST", m1)
        c3, _ = B.build(S.dev_seed("P33_DEV_SEED_OTHER"), docs, counts, "dev", "P33_DEV_SEED_OTHER", m1)
        check("same development seed -> identical challenges and truth", S.canonical(c1) == S.canonical(c2)
              and S.canonical(t1) == S.canonical(t2))
        check("different seed -> different ciphertexts", [x["ciphertext"] for x in c1["challenges"]]
              != [x["ciphertext"] for x in c3["challenges"]])

        audit = E.builder_audit(t1)
        check(f"builder audit: {audit['reencrypted_exactly']}/{audit['records']} re-encrypt under the evaluator's "
              f"independent ciphers", not audit["failures"] and audit["records"] == 400)
        conds = {r["condition"] for r in t1["truths"]}
        need = {"plain", "masked:G", "masked:T", "error:slip", "error:misspell", "error:omit"}
        check(f"every condition occurs ({sorted(conds)})", need <= conds)
        n3 = {r["params"].get("n3_type") for r in t1["truths"] if r["family"] == "N3"}
        check(f"every N3 type occurs ({sorted(n3)})", n3 == set(B.N3_TYPES))
        check("every ciphertext is 97 letters A-Z", all(len(x["ciphertext"]) == 97 and x["ciphertext"].isalpha()
                                                        and x["ciphertext"].isupper() for x in c1["challenges"]))
        check("plaintexts are 97 letters (recoverable families)", all(len(r["plaintext"]) == 97 for r in t1["truths"]
                                                                       if r["family"] in E.RECOVERABLE))
        ids = [x["id"] for x in c1["challenges"]]
        fams_in_order = [r["family"] for r in t1["truths"]]
        check("challenge order is shuffled (ids carry no family)", fams_in_order != sorted(fams_in_order))
        check("ids unique", len(set(ids)) == len(ids))

        # sealed path through the command line, with a test seed (never an acceptance seed)
        test_hex = S.dev_seed("P33_TEST_SEALED_ONLY").hex()
        out = Path(tmp) / "sealed"
        env = dict(os.environ, P33_TEST_SEED=test_hex)
        r = subprocess.run([sys.executable, "-I", str(HERE / "builder.py"), "--seed-env", "P33_TEST_SEED", "--pool",
                            str(pool), "--out", str(out), "--counts", "D1=5,O1=5,N3=5"], env=env, capture_output=True,
                           text=True)
        check("sealed build exits 0", r.returncode == 0)
        pub = json.loads((out / "challenges.json").read_text())
        check("sealed build writes no clear truth file", not (out / "truth.json").exists())
        truth = json.loads(S.unseal(bytes.fromhex(test_hex), (out / "truth.sealed").read_bytes()))
        leaked = [w for rec in truth["truths"] for w in (rec["plaintext"] or "", rec["source"]["doc"] if rec["source"] else "")
                  if w and (w in r.stdout or w in r.stderr or w in json.dumps(pub))]
        check("no plaintext or document id in the sealed build's output or public file", not leaked)
        try:
            S.unseal(S.dev_seed("wrong"), (out / "truth.sealed").read_bytes())
            check("wrong seed refused", False)
        except ValueError:
            check("wrong seed refused", True)
        r2 = subprocess.run([sys.executable, "-I", str(HERE / "evaluate.py"), "--challenges", str(out / "challenges.json"),
                             "--sealed", str(out / "truth.sealed"), "--seed-env", "P33_TEST_SEED"], env=env,
                            capture_output=True, text=True)
        check("evaluator opens the sealed truth and the builder audit passes", r2.returncode == 0 and "15/15" in r2.stdout)
        bad = dict(os.environ, P33_TEST_SEED="00" * 32)
        r3 = subprocess.run([sys.executable, "-I", str(HERE / "builder.py"), "--seed-env", "P33_TEST_SEED", "--pool",
                             str(Path(tmp) / "missing"), "--out", str(Path(tmp) / "x")], env=bad, capture_output=True,
                            text=True)
        check("a failing sealed build prints only the generic message", r3.returncode == 2 and "suppressed" in r3.stderr
              and "Traceback" not in r3.stderr)

        # commitments
        class A:
            truth = None
            sealed = None
            seed_env = None
            seed_file = None
            dev_seed = None
        tp = Path(tmp) / "t1.json"
        tp.write_text(json.dumps(t1))
        A.truth = str(tp)

        def opens(ch, tr):
            tp.write_text(json.dumps(tr))
            try:
                with redirect_stdout(io.StringIO()):
                    E.open_truth(A, ch)
                return True
            except SystemExit:
                return False
        check("untouched development build opens", opens(c1, t1))
        c_bad = copy.deepcopy(c1)
        x = c_bad["challenges"][3]["ciphertext"]
        c_bad["challenges"][3]["ciphertext"] = ("A" if x[0] != "A" else "B") + x[1:]
        check("altered ciphertext detected", not opens(c_bad, t1))
        t_bad = copy.deepcopy(t1)
        t_bad["truths"][5]["condition"] = "plain" if t_bad["truths"][5]["condition"] != "plain" else "masked:G"
        check("altered truth field detected (commitment)", not opens(c1, t_bad))
        c_bad2 = copy.deepcopy(c1)
        c_bad2["seed_commitment"] = "0" * 64
        check("altered seed commitment detected", not opens(c_bad2, t1))

        # scoring
        res = E.evaluate(t1, oracle_answers(t1), 0.9, TH)
        pr = res["pooled_recoverable"]
        check(f"oracle: top1 {pr['top1']['k']}/{pr['n']}, exact {pr['exact']['k']}/{pr['n']}, witnesses "
              f"{pr['witness_valid']['k']}/{pr['n']}", pr["top1"]["k"] == pr["n"] == pr["exact"]["k"]
              == pr["witness_valid"]["k"] == 280)
        check("oracle: every family certified and pooled standards met",
              all(v["certified"] for v in res["family_certification"].values()) and res["pooled_standards"]["all_met"])
        res = E.evaluate(t1, {"answers": []}, 0.9, TH)
        check("abstain-all: top1 0, no confident errors, standards not met",
              res["pooled_recoverable"]["top1"]["k"] == 0 and res["negatives"]["confidently_false"] == 0
              and not res["pooled_standards"]["all_met"])
        greedy = {"answers": [{"id": r["id"], "family": "D1", "confidence": 1.0} for r in t1["truths"]]}
        res = E.evaluate(t1, greedy, 0.9, TH)
        check("D1-everywhere: every negative counted confidently false and D1 not certified",
              res["negatives"]["confidently_false"] == 120 and not res["family_certification"]["D1"]["certified"])
        o1 = next(r for r in t1["truths"] if r["family"] == "O1" and r["params"]["mode"] == "VIG"
                  and "omit_index" not in r["params"])
        swapped = {"answers": [{"id": o1["id"], "family": "O1", "confidence": 1.0, "plaintext": o1["params"]["key_text"],
                                "claim": dict(E.truth_claim(o1), key_text=o1["plaintext"])}]}
        row = next(x for x in E.evaluate(t1, swapped, 0.9, TH)["rows"] if x["id"] == o1["id"])
        check("running-key pair rule: the key stream as answer scores 97 and its witness is valid",
              row["letters"] == 97 and row["witness_valid"] and row["stream"].startswith("key_text"))
        wrongclaim = {"answers": [{"id": o1["id"], "family": "O1", "confidence": 1.0, "plaintext": o1["plaintext"],
                                   "claim": dict(E.truth_claim(o1), mode="BEAU")}]}
        row = next(x for x in E.evaluate(t1, wrongclaim, 0.9, TH)["rows"] if x["id"] == o1["id"])
        check("a claim that does not re-encrypt is not a valid witness", not row["witness_valid"])

        # menu 2 (DESIGN 9.7): O3 lags 24-33 only; O1/O2 built as before but scored as confusers
        c4, t4 = B.build(S.dev_seed("P33_DEV_SEED_TEST"), docs, counts, "dev", "P33_DEV_SEED_TEST", "p33-dev-menu-2")
        check("menu 2: builder and evaluator strata agree",
              E.STRATA["p33-dev-menu-2"] == (B.MENU_V2["strata"]["recoverable"], B.MENU_V2["strata"]["negative"])
              and E.STRATA["p33-dev-menu-1"] == (B.MENU_V1["strata"]["recoverable"], B.MENU_V1["strata"]["negative"]))
        lags = {r["params"]["lag"] for r in t4["truths"] if r["family"] == "O3"}
        check(f"menu 2: every O3 lag in 24-33 ({min(lags)}-{max(lags)})", lags and min(lags) >= 24 and max(lags) <= 33)
        same = all(a["ciphertext"] == b["ciphertext"] for a, b, r in zip(c1["challenges"], c4["challenges"], t4["truths"])
                   if r["family"] != "O3")
        check("menu 2 changes only the O3 challenges of a build (same seed)", same and c4["menu"] == "p33-dev-menu-2")
        pool4 = B.Pool(docs)
        words4 = B.keyword_list()
        st2 = [B.build_one(S.DRBG(S.dev_seed("P33_DEV_SEED_TEST"), f"prog/{i}"), "N3", pool4, words4, B.MENU_V2)
               for i in range(600)]
        steps = [r["params"]["step"] for r in st2 if r["params"].get("n3_type") == "progressive"]
        check(f"menu 2: N3 progressive never uses step 13 ({len(steps)} drawn)", steps and 13 not in steps)
        a4 = E.builder_audit(t4)
        res = E.evaluate(t4, oracle_answers(t4), 0.9, TH)
        pr = res["pooled_recoverable"]
        check(f"menu 2 oracle: {pr['exact']['k']}/{pr['n']} exact, O1/O2 abstained, standards met, builder audit "
              f"{a4['reencrypted_exactly']}/{a4['records']}",
              pr["n"] == pr["exact"]["k"] == 200 and res["negatives"]["n"] == 200
              and res["negatives"]["confidently_false"] == 0 and res["pooled_standards"]["all_met"] and not a4["failures"])
        low = oracle_answers(t4)
        for a_ in low["answers"]:
            a_["confidence"] = 0.5 if a_["family"] not in ("OTHER", "ABSTAIN") else 0.0
        r_low = E.evaluate(t4, low, 0.9, TH)["pooled_recoverable"]
        check("a correct label below c* is not an identification (top1 0, top1_any 200)",
              r_low["top1"]["k"] == 0 and r_low["top1_any"]["k"] == 200)
        res = E.evaluate(t4, greedy, 0.9, TH)
        o3 = {"answers": [{"id": r["id"], "family": "O3", "confidence": 1.0} for r in t4["truths"] if r["family"] in ("O1", "O2")]}
        res2 = E.evaluate(t4, o3, 0.9, TH)
        check("menu 2: D1-everywhere counts all 200 confusers; O3 on a running key is confidently false",
              res["negatives"]["confidently_false"] == 200 and res2["negatives"]["confidently_false"] == 80)

        # independence and mutation
        src = (HERE / "evaluate.py").read_text()
        check("evaluate.py imports neither grammar nor builder",
              "import grammar" not in src and "import builder" not in src and "p32" not in src.split('"""', 2)[2])
        t_mut = copy.deepcopy(t1)
        d1 = next(r for r in t_mut["truths"] if r["family"] == "D1")
        d1["params"]["keyword"] = d1["params"]["keyword"][1:] + d1["params"]["keyword"][0]
        d2 = next(r for r in t_mut["truths"] if r["family"] == "D2")
        d2["params"]["clockwise"] = not d2["params"]["clockwise"]
        a2 = E.builder_audit(t_mut)
        check("builder audit catches corrupted D1 keyword and D2 direction", set(a2["failures"]) == {d1["id"], d2["id"]})

    print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
