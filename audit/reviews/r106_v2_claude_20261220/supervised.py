"""Run the artificial-case probe under jobs3.supervised_worker (60 s wall/CPU caps, controller CPU included)."""
import sys, json
from pathlib import Path
V2 = Path(sys.argv[1]); out = Path(sys.argv[2]); book = sys.argv[3]
sys.path.insert(0, str(V2))
import jobs3
cmd = [sys.executable, "-B", "-I", str(Path(__file__).with_name("time_case.py")), str(V2), str(out), book]
print(json.dumps(jobs3.supervised_worker(cmd, out), indent=1))
