"""Independent recount of P34-B gates G1-G5 from answers.json + truth.json.
Does not import audit/p33/evaluate.py or audit/p34/o3_discrimination.py."""
import json, sys, collections
ans_path, truth_path, out_path = sys.argv[1:4]
A = {a["id"]: a for a in json.load(open(ans_path))["answers"]}
T = json.load(open(truth_path))["truths"]
CSTAR = 0.5
NEG = {"N1", "N2", "N3", "O1", "O2"}; ENG = {"O1", "O2"}; DOC = {"D1", "D2", "D3", "D4"}
named = collections.Counter(); n = collections.Counter(); ids = collections.defaultdict(list)
o3_top1 = 0; o3_exact = 0; o3_exact_strict = 0; missing = 0
for r in T:
    f = r["family"]; n[f] += 1
    a = A.get(r["id"])
    if a is None:
        missing += 1; continue
    is_o3 = a.get("family") == "O3" and float(a.get("confidence", 0)) >= CSTAR
    if is_o3:
        named[f] += 1; ids[f].append(r["id"])
    if f == "O3" and is_o3:
        o3_top1 += 1
        pt = a.get("plaintext") or ""
        if pt == r["plaintext"]:
            o3_exact += 1; o3_exact_strict += 1
        elif r.get("plaintext_scheduled") and pt == r["plaintext_scheduled"]:
            o3_exact += 1
g1 = sum(named[f] for f in NEG); g2 = sum(named[f] for f in ENG); g3 = sum(named[f] for f in DOC)
res = {"counts": dict(n), "missing_answers": missing,
       "G1": {"k": g1, "n": sum(n[f] for f in NEG), "ok": g1 <= 2},
       "G2": {"k": g2, "n": sum(n[f] for f in ENG), "ok": g2 <= 1},
       "G3": {"k": g3, "n": sum(n[f] for f in DOC), "ok": g3 <= 1},
       "G4": {"k": o3_top1, "n": n["O3"], "rate": o3_top1 / n["O3"], "ok": o3_top1 >= 0.8 * n["O3"]},
       "G5": {"k": o3_exact, "n": o3_top1, "rate": o3_exact / o3_top1 if o3_top1 else 0.0,
              "exact_true_plaintext_only": o3_exact_strict, "ok": o3_top1 > 0 and o3_exact >= 0.5 * o3_top1},
       "o3_named_by_family": dict(named), "o3_named_ids_non_o3": {f: v for f, v in ids.items() if f != "O3"}}
res["GO"] = all(res[g]["ok"] for g in ("G1", "G2", "G3", "G4", "G5"))
json.dump(res, open(out_path, "w"), indent=1, sort_keys=True)
print(json.dumps({g: res[g] for g in ("G1", "G2", "G3", "G4", "G5")}), "GO" if res["GO"] else "NO GO", "missing", missing)
