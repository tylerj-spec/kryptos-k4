#!/usr/bin/env python3
"""Complete immutable output manifests, including failed attempts; no search."""
import argparse
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import protocol3 as p

MANIFESTS = {"joint":"JOINT_OUTPUTS.sha256","evaluation":"EVALUATION_OUTPUTS.sha256"}
CASE_FILES = {"INITIAL_STATES.jsonl","GLOBAL_IMPROVEMENTS.jsonl","PRIMARY_STAGES.jsonl","FINAL_STATES.jsonl",
              "OUTER_BLOCKS.jsonl","PROGRESS.json","CASE_RESULT.json","CASE_STARTED.json","RESOURCES.json","STDOUT.txt","STDERR.txt"}

def output_paths(mode):
    root = HERE/p.OUTPUT_NAMES[mode]
    p.need(not root.is_symlink(),"output root symlink")
    paths = set()
    for name in (mode+"_resources.json",mode+"_ATTEMPT.json"):
        file = HERE/name
        p.need(file.is_file() and not file.is_symlink(),"attempt/resource receipt absent")
        paths.add(p.BASE+name)
    if not root.exists():
        p.need(p.parse((HERE/(mode+"_resources.json")).read_bytes())["status"] == "INCOMPLETE","absent output requires failed wrapper")
        return paths
    p.need(root.is_dir(),"output root not a directory")
    for file in root.rglob("*"):
        p.need(not file.is_symlink(),"output symlink refused")
        if file.is_file():
            paths.add(file.relative_to(p.ROOT).as_posix())
    return paths

def freeze(mode):
    raw = p.manifest_bytes(output_paths(mode))
    p.write_once(HERE/MANIFESTS[mode],raw)
    return {"mode":mode,"manifest":MANIFESTS[mode],"sha256":p.sha(raw),"files":len(raw.splitlines()),
            "note":"Hash freeze only; commit/push before any truth evaluation. Failed attempts remain spent."}

def expected_paths(mode):
    root = p.BASE+p.OUTPUT_NAMES[mode]+"/"
    outer = {p.BASE+mode+"_resources.json",p.BASE+mode+"_ATTEMPT.json"}
    common = {"STARTED.json","PROGRESS.json","JOB_RESULT.json"}
    if mode == "joint":
        common |= {"CONTROLS.json","CASE_RESULTS.json","ANSWERS.json"}
        return outer|{root+n for n in common}|{root+f"D{i:03d}/"+n for i in range(25) for n in CASE_FILES}
    return outer|{root+n for n in common|{"REPORT.json"}}

def resource_complete(row,mode):
    budget = {k:p.BUDGETS[mode][k] for k in ("max_wall_seconds","max_cpu_seconds","max_ram_mb")}
    p.need(row.get("wrapper") == "audit/run_bounded_agg.py" and row.get("budget") == budget,"aggregate resource identity")
    for field in ("wall_seconds","cpu_seconds","aggregate_peak_rss_mb"):
        p.need(type(row.get(field)) in (int,float) and 0 <= row[field] < float("inf"),"invalid resource metric")
    return (row.get("status") == "COMPLETE" and row.get("exit_code") == 0 and row.get("reason") is None and
            row.get("samples",0) > 0 and row["wall_seconds"] <= budget["max_wall_seconds"] and
            row["cpu_seconds"] <= budget["max_cpu_seconds"] and row["aggregate_peak_rss_mb"] <= budget["max_ram_mb"])

class FrozenBundle:
    def __init__(self,revision,mode):
        self.commit,self.mode = p.commit(revision),mode
        self.prefix = p.BASE+p.OUTPUT_NAMES[mode]+"/"
        raw = p.blob(self.commit,p.BASE+MANIFESTS[mode])
        self.manifest_sha256,self.pins = p.sha(raw),p.manifest(raw)
        outer = {p.BASE+mode+"_resources.json",p.BASE+mode+"_ATTEMPT.json"}
        p.need(all(name.startswith(self.prefix) or name in outer for name in self.pins),"unscoped output manifest path")
        tree = set(p.git("ls-tree","-r","--name-only",self.commit,"--",self.prefix).decode().splitlines())
        p.need(set(self.pins) == tree|outer,"output manifest is incomplete")
        for name,h in self.pins.items():
            entry = p.git("ls-tree",self.commit,"--",name).decode().strip()
            p.need(entry.startswith(("100644 blob ","100755 blob ")),"nonregular frozen output")
            p.blob(self.commit,name,h)

    def raw(self,name):
        path = self.prefix+name
        p.need(path in self.pins,"required output absent: "+name)
        return p.blob(self.commit,path,self.pins[path])

    def read(self,name):
        return p.parse(self.raw(name))

    def outer(self,name):
        path = p.BASE+name
        return p.parse(p.blob(self.commit,path,self.pins[path]))

def require_complete(bundle,provenance):
    p.ancestor(provenance["readiness_commit"],bundle.commit)
    resource = bundle.outer(bundle.mode+"_resources.json")
    p.need(resource_complete(resource,bundle.mode),"INCOMPLETE resource failure overrides all result claims")
    p.need(set(bundle.pins) == expected_paths(bundle.mode),"complete file set differs")
    start,result,claim = bundle.read("STARTED.json"),bundle.read("JOB_RESULT.json"),bundle.outer(bundle.mode+"_ATTEMPT.json")
    p.need(start["mode"] == bundle.mode and start["provenance"]["source_commit"] == provenance["source_commit"] and
           start["provenance"]["readiness_commit"] == provenance["readiness_commit"] and result["status"] == "COMPLETE", "frozen job/source differs")
    p.need(claim["retry_allowed"] is False and claim["readiness_commit"] == provenance["readiness_commit"] and
           claim["command"] == resource["command"] and claim["mode"] == bundle.mode and
           start["claim_sha256"] == bundle.pins[p.BASE+bundle.mode+"_ATTEMPT.json"],"attempt/resource claim mismatch")
    command = claim["command"]
    p.need(type(command) is list and len(command) >= 10 and type(command[0]) is str and command[0].startswith("/"),"job command schema")
    suffix = "/r106/phase2_v2/jobs3.py"
    p.need(type(command[3]) is str and command[3].endswith(suffix),"job script differs")
    root = command[3][:-len(suffix)]
    p.need(root.startswith("/") and str(Path(root)) == root and ".." not in Path(root).parts,"execution root differs")
    expected = [command[0],"-B","-I",root+suffix,"--run",bundle.mode,"--readiness",root+"/"+p.BASE+"RUN_READINESS.json",
                "--readiness-commit",provenance["readiness_commit"]]
    if bundle.mode == "evaluation":
        expected += ["--joint-freeze",start["joint_freeze"]]
    else:
        p.need(start["joint_freeze"] is None,"joint consumed another answer freeze")
    p.need(command == expected and claim["readiness_sha256"] == provenance["readiness_sha256"],"fixed invocation/readiness differs")
    p.need(start["pid"] == start["pgid"] and start["retries_allowed"] == 0,"controller/group identity")
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",choices=tuple(MANIFESTS),required=True)
    print(p.encode(freeze(parser.parse_args().freeze)).decode(),end="")
