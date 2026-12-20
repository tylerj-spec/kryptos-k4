"""Recount RNG reconstruction vs the search's 814 stream receipts and 400 outer rows (artificial case)."""
import sys, json
from pathlib import Path
V2 = Path(sys.argv[1]); out = Path(sys.argv[2])
sys.path.insert(0, str(V2 / "recount"))
import core
res = json.loads((out / "CASE_RESULT.json").read_text())
rep = core.reproduce_streams("D999", 4)
mism = [d for d in res["streams"] if res["streams"][d] != rep["records"].get(d)]
missing = set(rep["records"]) ^ set(res["streams"])
rows = [json.loads(l) for l in (out / "OUTER_BLOCKS.jsonl").read_text().splitlines()]
blk_bad = sum(1 for r in rows if (r["swap"]["u"], r["swap"]["v"], r["acceptance_word"]) !=
              (rep["blocks"][r["start"], r["block"]]["u"], rep["blocks"][r["start"], r["block"]]["v"], rep["blocks"][r["start"], r["block"]]["word"]))
init = [json.loads(l) for l in (out / "INITIAL_STATES.jsonl").read_text().splitlines()]
init_bad = sum(1 for r in init if (r["A"], r["B"], r["c"], r["starts"]) != tuple(rep["initials"][r["start"]][:3]) + (rep["initials"][r["start"]][3],))
print(json.dumps({"streams_search": len(res["streams"]), "streams_recount": len(rep["records"]), "record_mismatches": len(mism),
                  "domain_set_difference": len(missing), "outer_rows": len(rows), "outer_u_v_word_mismatches": blk_bad,
                  "initial_rows": len(init), "initial_mismatches": init_bad}))
