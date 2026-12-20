"""Post-freeze literal saved-witness/count evaluation; never rerun an optimizer."""
import sys
import protocol3 as p
from freeze3 import FrozenBundle, require_complete
from retention3 import FULL_FILES, EVENT_FILE
CONTROL_COUNTS = p.CONTROL_COUNTS
sys.path.insert(0,str(p.HERE.parent))
import reference106 as reference

COORD = ("global_proposal","block","local_proposal")
COUNT_KEYS = {"kernel_proposals","proposal_types","accepted_types","acceptance_words","outer_decisions","outer_accepted","global_improvements"}

def same(a,b,label):
    p.need(p.encode(a) == p.encode(b),label+" differs")

def number(v,lo,hi,label):
    p.need(type(v) in (int,float) and lo <= v <= hi,label+" invalid")

def state_key(row):
    return {k:row[k] for k in (*p.STATE_FIELDS,*COORD)}

def ref(row):
    return {"state_id":row["state_id"],"integer_score":row["integer_score"]}

def stream_after(domain,n):
    return {"domain":domain,"words_consumed":n,"blocks_generated":(n+7)//8,"buffer_position":(n-1)%8+1 if n else 0}

def consume(domain,lag,n,joint=False):
    rng = p.Stream(domain)
    for t in range(n):
        p.move(p.joint_kind(t) if joint else p.conditional_kind(t),lag,rng)
    return rng.record()

def check_counts(c,types,words,outer,improvements,label):
    same(set_as_list(c),sorted(COUNT_KEYS),label+" fields")
    same(c["proposal_types"],types,label+" move counts")
    same(c["kernel_proposals"],sum(types),label+" proposals")
    same(c["acceptance_words"],words,label+" words")
    same(c["outer_decisions"],outer,label+" outer decisions")
    same(c["global_improvements"],improvements,label+" improvements")
    p.need(type(c["accepted_types"]) is list and len(c["accepted_types"]) == 4,label+" acceptance shape")
    for a,m in zip(c["accepted_types"],types):
        p.need(type(a) is int and 0 <= a <= m,label+" accepted count")
    p.need(type(c["outer_accepted"]) is int and 0 <= c["outer_accepted"] <= outer,label+" outer accepts")

def set_as_list(value):
    p.need(type(value) is dict,"object required")
    return sorted(value)

def add_counts(a,b):
    return {k:[x+y for x,y in zip(v,b[k])] if type(v) is list else v+b[k] for k,v in a.items()}

def lines(bundle,name,full=False):
    raw = bundle.raw(name)
    out = []
    for line in raw.splitlines(keepends=True):
        p.need(line.endswith(b"\n") and line.strip() and (not full or len(line) <= 16384),"invalid witness JSONL")
        out.append(p.parse(line))
    return out,raw

def check_case(bundle,row,scores,completion):
    ident = row["id"]
    docs,raws = {},{}
    for name in FULL_FILES:
        docs[name],raws[name] = lines(bundle,ident+"/"+name,True)
    blocks,blockraw = lines(bundle,ident+"/OUTER_BLOCKS.jsonl")
    raws["OUTER_BLOCKS.jsonl"] = blockraw
    records = sorted((r for rows in docs.values() for r in rows),key=lambda r:r["event_sequence"])
    p.need(1218 <= len(records) <= 9984,"full witness count outside successful allowance")
    by_id = {}
    for i,r in enumerate(records):
        same(set_as_list(r),sorted((*p.STATE_FIELDS,*p.META_FIELDS)),"state schema")
        same((r["case"],r["event_sequence"],r["state_id"]),(ident,i,f"{ident}:E{i:06d}"),"state identity")
        p.need(r["arm"] in ("primary","diagnostic") and type(r["start"]) is int and r["start"] in (0,1),"state trajectory")
        same((r["L"],r["s1"],r["s2"]),(row["L"],row["s1"],row["s2"]),"state parameters")
        p.need(type(r["global_proposal"]) is int and -1 <= r["global_proposal"] < 216200,"state proposal coordinate")
        g = r["global_proposal"]
        if g == -1:
            coordinate = (-1,None,-1)
        elif r["arm"] == "diagnostic" or g < 18000:
            coordinate = (g,None,g)
        else:
            k,offset = divmod(g-18000,991)
            coordinate = (g,k,offset-1)
        same(tuple(r[k] for k in COORD),coordinate,"literal state coordinate")
        reference.witness(row["ciphertext"],r,scores)
        source = r["source_state_id"]
        if source is not None:
            p.need(source in by_id,"source ref is not strictly earlier")
            same(state_key(r),state_key(by_id[source]),"source copy/coordinate")
            p.need((r["arm"],r["start"]) == (by_id[source]["arm"],by_id[source]["start"]) or
                   (r["event"] == "initial" and r["arm"] == "diagnostic" and by_id[source]["arm"] == "primary" and
                    r["start"] == by_id[source]["start"]),"cross-arm source leakage")
        by_id[r["state_id"]] = r
    for name,rs in docs.items():
        p.need(all(EVENT_FILE.get(r["event"]) == name for r in rs),"event/file mismatch")
        p.need(all(a["event_sequence"] < b["event_sequence"] for a,b in zip(rs,rs[1:])),"file emission order")
    same([(r["arm"],r["start"],r["event"],r["global_proposal"]) for r in docs[FULL_FILES[0]]],
         [(a,s,"initial",-1) for a,s in p.ORDER],"paired initial order")
    same([r["event_sequence"] for r in docs[FULL_FILES[0]]],list(range(4)),"all initials precede work")
    expected_stages = []
    for s in range(2):
        expected_stages += [(s,"initialization_best"),(s,"initialization_final")]
        for k in range(200):
            expected_stages += [(s,"outer_immediate_B"),(s,"inner_best"),(s,"inner_final")]
    same([(r["start"],r["event"]) for r in docs[FULL_FILES[2]]],expected_stages,"stage role order")
    p.need(all(r["arm"] == "primary" for r in docs[FULL_FILES[2]]),"diagnostic has conditional stages")
    same([(r["arm"],r["start"],r["event"]) for r in docs[FULL_FILES[3]][:8]],
         [(a,s,e) for a,s in p.ORDER for e in ("final_start_best","final_start_state")],"final role order")
    p.need(len(docs[FULL_FILES[3]]) == 10 and len(blocks) == 400,"fixed final/block inventory")
    result_raw = bundle.raw(ident+"/CASE_RESULT.json")
    result = p.parse(result_raw)
    same(set_as_list(result),sorted(("schema","status","case","schedule","counts","completed_trajectories","pending_outer_decisions",
        "initial_refs","starts","arms","streams","paired_setup_timing","model_sha256","new_S105_calls","resource_status",
        "worker_timing_before_result_write","output_accounting")),"case result fields")
    same(len(result["starts"]),4,"start summary count")
    same(sorted(result["arms"]),["diagnostic","primary"],"arm keys")
    same((result["schema"],result["case"],result["status"]),("r106-v2-case-result-v1",ident,"COMPLETE"),"case result identity")
    same(result["schedule"],{"initialization":18000,"blocks":200,"inner":990,"joint":216200},"production schedule")
    same((result["completed_trajectories"],result["pending_outer_decisions"],result["new_S105_calls"]),(4,0,0),"completed work")
    same(result["model_sha256"],p.MODEL_SHA,"model pin")
    same(result["resource_status"],"PENDING_EXTERNAL_CASE_WATCHDOG","worker resource marker")
    stream_map,expected_streams = result["streams"],{}
    def get(r):
        same(set_as_list(r),["integer_score","state_id"],"state ref schema")
        p.need(r["state_id"] in by_id,"unknown state ref")
        x = by_id[r["state_id"]]
        same(r,ref(x),"state ref score")
        return x
    initial_rows = {(r["arm"],r["start"]):r for r in docs[FULL_FILES[0]]}
    for s in range(2):
        d = f"solve/{ident}/paired-start/{s}"
        rng = p.Stream(d)
        A,B = rng.alphabet(),rng.alphabet()
        c,starts = rng.below(26),[rng.below(26) for _ in range(row["L"])]
        expected_streams[d] = rng.record()
        for arm in ("primary","diagnostic"):
            initial = initial_rows[arm,s]
            same((initial["A"],initial["B"],initial["c"],initial["starts"]),(A,B,c,starts),"paired fresh initial")
            same(result["initial_refs"][f"{arm}/{s}"],ref(initial),"initial ref")
    start_reports,totals = [],None
    for j,(arm,s) in enumerate(p.ORDER):
        stats = result["starts"][j]
        same((stats["arm"],stats["start"]),(arm,s),"trajectory order")
        history = [r for r in docs[FULL_FILES[1]] if (r["arm"],r["start"]) == (arm,s)]
        last = initial_rows[arm,s]
        for h in history:
            p.need(h["global_proposal"] > last["global_proposal"] and h["integer_score"] > last["integer_score"],"strict global history")
            last = h
        best,end = get(stats["best"]),get(stats["final"])
        same(best,docs[FULL_FILES[3]][2*j],"best/final list ref")
        same(end,docs[FULL_FILES[3]][2*j+1],"end/final list ref")
        same(state_key(best),state_key(last),"first global best")
        p.need(all(r["integer_score"] <= best["integer_score"] for r in records if (r["arm"],r["start"]) == (arm,s)),"saved state exceeds global best")
        types = [192000,200,12000,12000] if arm == "primary" else [172960,21620,10810,10810]
        check_counts(stats["counts"],types,216200,200 if arm == "primary" else 0,len(history),"trajectory")
        domains = []
        if arm == "primary":
            prefix = f"nested/{ident}/start/{s}"
            qd,ad = prefix+"/initial-proposals",prefix+"/initial-accept"
            expected_streams[qd],expected_streams[ad] = consume(qd,row["L"],18000),stream_after(ad,18000)
            domains += [qd,ad]
            init = stats["initialization"]
            initial_history = [h for h in history if h["global_proposal"] < 18000]
            ibest,ifinal = get(init["best"]),get(init["final"])
            same((ibest["event"],ifinal["event"]),("initialization_best","initialization_final"),"initialization roles")
            same(state_key(ibest),state_key(initial_history[-1] if initial_history else initial_rows[arm,s]),"initialization best")
            p.need(ibest["integer_score"] >= ifinal["integer_score"] and ibest["B"] == ifinal["B"] == initial_rows[arm,s]["B"],"conditional initialization")
            check_counts(init["counts"],[16000,0,1000,1000],18000,0,len(initial_history),"initialization")
            cumulative = init["counts"]
            previous = init["best"]
            oq,oa = p.Stream(prefix+"/outer-proposals"),p.Stream(prefix+"/outer-accept")
            domains += [oq.domain,oa.domain]
            for k in range(200):
                b = blocks[200*s+k]
                same((b["case"],b["start"],b["block"]),(ident,s,k),"block order")
                same(b["pre_current"],previous,"accepted-current chain")
                pre,immediate,inner_best,inner_final = [get(b[x]) for x in ("pre_current","immediate","inner_best","inner_final")]
                p.need(pre["event_sequence"] < immediate["event_sequence"] and
                       get(b["pre_global_best"])["event_sequence"] < immediate["event_sequence"] < inner_best["event_sequence"] < inner_final["event_sequence"],
                       "block reference chronology")
                _,u,v = p.move(1,row["L"],oq)
                same(b["swap"],{"u":u,"v":v},"outer B draw")
                inv = list(pre["b"])
                inv[u],inv[v] = inv[v],inv[u]
                expected = reference.from_starts(row["ciphertext"],pre["A"],inv,row["L"],row["s1"],row["s2"],pre["c"],pre["starts"])
                same({f:immediate[f] for f in ("A","b","c","starts")},{"A":pre["A"],"b":inv,"c":pre["c"],"starts":pre["starts"]},"immediate B state")
                same({f:immediate[f] for f in expected},expected,"literal immediate B inverse")
                index = 18000+991*k
                same(tuple(immediate[f] for f in COORD),(index,k,-1),"immediate coordinates")
                same([r["event"] for r in (immediate,inner_best,inner_final)],["outer_immediate_B","inner_best","inner_final"],"block role refs")
                p.need(inner_best["B"] == inner_final["B"] == immediate["B"] and
                       inner_best["integer_score"] >= max(immediate["integer_score"],inner_final["integer_score"]),"block best/final or B changed")
                for r in (inner_best,inner_final):
                    p.need(index <= r["global_proposal"] <= index+990 and r["block"] == k,"inner source coordinate")
                before_h = [h for h in history if h["global_proposal"] < index]
                through_h = [h for h in history if h["global_proposal"] <= index+990]
                same(state_key(get(b["pre_global_best"])),state_key(before_h[-1] if before_h else initial_rows[arm,s]),"pre global best")
                same(state_key(get(b["post_global_best"])),state_key(through_h[-1] if through_h else initial_rows[arm,s]),"post global best")
                ih = sum(index < h["global_proposal"] <= index+990 for h in history)
                bh = sum(index <= h["global_proposal"] <= index+990 for h in history)
                check_counts(b["inner_counts"],[880,0,55,55],990,0,ih,"inner block")
                word,T = oa.word(),p.linear((3.5,30.0)[s],k,200)
                accepted = p.accept(pre["integer_score"],inner_best["integer_score"],word,T)
                same((b["acceptance_word"],b["temperature"],b["accepted"]),(word,T,accepted),"outer acceptance")
                same(b["post_current"],b["inner_best"] if accepted else b["pre_current"],"outer rollback/accept")
                p.need(get(b["post_global_best"])["event_sequence"] <= inner_final["event_sequence"],"future global-best reference")
                check_counts(b["block_counts"],[880,1,55,55],991,1,bh,"whole block")
                delta = {"kernel_proposals":1,"proposal_types":[0,1,0,0],"accepted_types":[0,int(accepted),0,0],
                         "acceptance_words":1,"outer_decisions":1,"outer_accepted":int(accepted),"global_improvements":bh-ih}
                same(b["block_counts"],add_counts(b["inner_counts"],delta),"block accounting sum")
                cumulative = add_counts(cumulative,b["block_counts"])
                same(b["cumulative_start_counts"],cumulative,"cumulative counts")
                qd,ad = prefix+f"/block/{k}/proposals",prefix+f"/block/{k}/accept"
                qr,ar = consume(qd,row["L"],990),stream_after(ad,990)
                expected_streams[qd],expected_streams[ad] = qr,ar
                domains += [qd,ad]
                same(b["streams"],{"inner_proposals":qr,"inner_acceptance":ar,"outer_proposals":oq.record(),"outer_acceptance":oa.record()},"block RNG receipts")
                previous = b["post_current"]
            same(cumulative,stats["counts"],"primary cumulative/final counts")
            same(state_key(end),state_key(get(previous)),"primary final current")
            expected_streams[oq.domain],expected_streams[oa.domain] = oq.record(),oa.record()
            same(stats["counts"]["accepted_types"][1],stats["counts"]["outer_accepted"],"primary B acceptance total")
        else:
            same((stats["initialization"],stats["block_summary_and_checkpoint_time"]),(None,None),"diagnostic has no inner stages")
            qd,ad = f"joint/{ident}/start/{s}/proposals",f"joint/{ident}/start/{s}/accept"
            expected_streams[qd],expected_streams[ad] = consume(qd,row["L"],216200,True),stream_after(ad,216200)
            domains += [qd,ad]
        same(stats["domain_refs"],sorted(domains),"trajectory domain refs")
        same(stats["initial_domain"],f"solve/{ident}/paired-start/{s}","paired initial domain")
        totals = stats["counts"] if totals is None else add_counts(totals,stats["counts"])
        start_reports.append({"arm":arm,"start":s,"best":best,"final":end})
    same(stream_map,expected_streams,"all814 stream receipts")
    same(result["counts"],totals,"case count sum")
    same(len(stream_map),814,"domain count")
    for i,arm in enumerate(("primary","diagnostic")):
        states = [get(result["starts"][2*s+i]["best"]) for s in range(2)]
        s = max(range(2),key=lambda s:(states[s]["integer_score"],-s))
        winner = docs[FULL_FILES[3]][8+i]
        same((winner["arm"],winner["start"],winner["event"]),(arm,s,"arm_winner"),"arm winner")
        same(winner["source_state_id"],states[s]["state_id"],"winner copies final start best")
        agreements = [sum(a == b for a,b in zip(states[s]["plaintext"],r["plaintext"])) for r in states]
        same(result["arms"][arm],{"winner_start":s,"best_state":ref(winner),"start_best_refs":[ref(r) for r in states],
            "agreements_to_winner":agreements,"nominated":winner["integer_score"] >= -4300000 and agreements[1-s] >= 90,
            "score_threshold_integer":-4300000,"agreement_threshold":90,"authority":"PRIMARY_GATES" if arm == "primary" else "DESCRIPTIVE_ONLY"},"arm nomination")
    progress = bundle.read(ident+"/PROGRESS.json")
    same((progress["status"],progress["counts"],progress["completed_trajectories"],progress["pending_outer_decisions"],progress["active_streams"]),
         ("COMPLETE",totals,4,0,{}),"final progress")
    accounting = result["output_accounting"]
    same(accounting["full_state_rows"],len(records),"retained row accounting")
    same(accounting["reserved_full_state_rows"],0,"no reserve on success")
    same(sum(accounting["bytes_by_file"].values()),accounting["worker_serialized_bytes"],"serialized byte sum")
    same(sum(accounting["writes_by_file"].values()),accounting["write_calls"],"write count sum")
    p.need(set(accounting["bytes_by_file"]) == set(accounting["writes_by_file"]) and
           set(accounting["bytes_by_file"]) <= set((*FULL_FILES,"OUTER_BLOCKS.jsonl","CASE_STARTED.json","CASE_RESULT.json","PROGRESS.json")),
           "unexpected charged case file")
    same(accounting["writes_by_file"]["PROGRESS.json"],1270,"all progress replacements")
    for name,raw in {**raws,"CASE_RESULT.json":result_raw,"CASE_STARTED.json":bundle.raw(ident+"/CASE_STARTED.json")}.items():
        same(accounting["bytes_by_file"].get(name,0),len(raw),"append/single-write byte charge "+name)
        expected_writes = len(raw.splitlines()) if name.endswith(".jsonl") else 1
        same(accounting["writes_by_file"].get(name,0),expected_writes,"write calls "+name)
    p.need(accounting["bytes_by_file"]["PROGRESS.json"] >= len(bundle.raw(ident+"/PROGRESS.json")),"progress replacements undercounted")
    resource_raw = bundle.raw(ident+"/RESOURCES.json")
    resources = p.parse(resource_raw)
    same(resources["schema"],"r106-v2-case-resources-v1","resource schema")
    same(resources["worker_output_accounting"],accounting,"external/worker accounting")
    logs = sum(len(bundle.raw(ident+"/"+name)) for name in ("STDOUT.txt","STDERR.txt"))
    same(resources["external_log_bytes"],logs,"external log bytes")
    same(resources["resource_serialized_bytes"],len(resource_raw),"resource self size")
    total_bytes = accounting["worker_serialized_bytes"]+logs+len(resource_raw)
    same(resources["case_output_cumulative_bytes"],total_bytes,"complete output bytes")
    p.need(accounting["worker_serialized_bytes"]+logs <= 63*2**20 and total_bytes <= 64*2**20,"case retention cap")
    same((resources["status"],resources["reason"],resources["exit_code"]),("COMPLETE",None,0),"case resource result")
    same(resources["budget"],{"max_wall_seconds":60.0,"max_cpu_seconds":60,"max_ram_mb":2048},"case budget")
    for f in ("aggregate_peak_rss_mb","wait4_peak_rss_mb"):
        number(resources[f],0,2048,f)
    number(resources["wall_seconds_before_receipt_write"],0,60,"case pre-write wall")
    number(resources["cpu_seconds_before_receipt_write"],0,60,"case pre-write CPU")
    same(resources["unexpected_descendants"],[],"case descendants")
    controller = bundle.read("STARTED.json")
    same((resources["controller_pid"],resources["expected_pgid"]),(controller["pid"],controller["pgid"]),"controller identity")
    same(resources["observed_pgids"],[controller["pgid"]],"case group observations")
    same((resources["sample_interval_s"],resources["workers"],resources["numerical_threads"],resources["retries"]),(.02,1,1,0),"case supervisor settings")
    p.need(type(resources["samples"]) is int and resources["samples"] >= 1,"missing case samples")
    command = bundle.outer("joint_ATTEMPT.json")["command"]
    same(resources["command"],[command[0],"-B","-I",command[3],"--worker","--case",ident,
         "--parent-pid",str(controller["pid"]),"--parent-pgid",str(controller["pgid"])],"worker command")
    same(resources["cleanup"],"DIRECT_CHILD_REAPED_NO_EXPECTED_DESCENDANTS","cleanup")
    started = bundle.read(ident+"/CASE_STARTED.json")
    same(started,{"case":ident,"worker_pid":resources["worker_pid"],"controller_pid":resources["controller_pid"],
                  "pgid":resources["expected_pgid"],"retries_allowed":0},"case identity")
    same(completion["status"],"COMPLETE","post-write completion")
    same(completion["schema"],"r106-v2-case-completion-v1","completion schema")
    same(completion["reason"],None,"post-write completion reason")
    same((completion["case"],completion["resource_sha256"],completion["worker_result_sha256"],completion["case_output_cumulative_bytes"],completion["resource_serialized_bytes"]),
         (ident,p.sha(resource_raw),p.sha(result_raw),total_bytes,len(resource_raw)),"completion bindings")
    number(completion["wall_seconds_including_resource_write"],resources["wall_seconds_before_receipt_write"],60,"post-write wall")
    number(completion["cpu_seconds_including_resource_write"],resources["cpu_seconds_before_receipt_write"],60,"post-write CPU")
    return result,by_id,len(records)

def decision(reports):
    positives = [r for r in reports if r["class"] == "positive"]
    decoys = [r for r in reports if r["class"] in ("uniform","shuffled")]
    rivals = [r for r in reports if r["class"] == "reset_rival"]
    same((len(positives),len(decoys),len(rivals)),(10,10,5),"fixed denominators")
    endpoints = {str(n):sum(r["primary"]["matches"] >= n for r in positives) for n in (80,90,95,97)}
    lags = {str(L):sum(r["primary"]["matches"] >= 90 for r in positives if r["L"] == L) for L in range(1,6)}
    recovery = endpoints["90"] >= 6 and endpoints["97"] >= 2 and all(v >= 1 for v in lags.values())
    good = sum(r["primary"]["nominated"] and r["primary"]["matches"] >= 90 for r in positives)
    bad = sum(r["primary"]["nominated"] and r["primary"]["matches"] < 90 for r in positives)
    false = sum(r["primary"]["nominated"] for r in decoys)
    nominated_rivals = [{"case":r["case"],"name":r["name"],"matches":r["primary"]["matches"],
        "interpretation":"EXACT_EQUIVALENT_PLAINTEXT" if r["primary"]["matches"] == 97 else "PARTIAL_OR_WRONG_PLAINTEXT",
        "written_scope_disposition":"REQUIRED_BEFORE_VALIDATION"} for r in rivals if r["primary"]["nominated"]]
    admission = good >= 4 and bad == 0 and false == 0 and not nominated_rivals
    return {"development_verdict":"DEV_NO_POWER_V2" if not recovery else "DEV_PASS_V2" if admission else "RECOVERY_PASS_VALIDATION_BLOCKED",
        "primary_positive_endpoints":endpoints,"primary_positive90_by_lag":lags,"primary_recovery_bar_pass":recovery,
        "correct_primary_nominations_at_least90":good,"wrong_primary_nominations_below90":bad,
        "primary_operational_decoy_nominations":false,"primary_rivals_requiring_disposition":nominated_rivals,
        "diagnostic_positive_endpoints":{str(n):sum(r["diagnostic"]["matches"] >= n for r in positives) for n in (80,90,95,97)},
        "diagnostic_operational_decoy_nominations":sum(r["diagnostic"]["nominated"] for r in decoys),
        "diagnostic_authority":"DESCRIPTIVE_ONLY_NO_PRIMARY_RESCUE_OR_THIRD_VERSION"}

def evaluate(out,revision,provenance):
    p.need(revision is not None,"joint answer freeze required before truth")
    bundle = FrozenBundle(revision,"joint")
    job = require_complete(bundle,provenance)
    controls = bundle.read("CONTROLS.json")
    same(controls,job["controls"],"control copy")
    same(controls["counts"],CONTROL_COUNTS,"mandatory control counts")
    same((controls["status"],controls["proposal_types"],controls["kernel_sha256"],controls["reference_sha256"]),
         ("PASS",[3840,240,200,200],p.KERNEL_SHA,p.REFERENCE_SHA),"control status/pins")
    rows = p.load_challenges()
    truth = p.parse(p.blob(p.INPUT_SOURCE,p.TRUTH_PATH,p.TRUTH_SHA))
    planted = {r["id"]:r for r in truth["cases"]}
    same(sorted(planted),[r["id"] for r in rows],"truth identities")
    scores = reference.load_scores(p.ROOT/p.MODEL_PATH)
    reports,answers,witnesses = [],[],0
    completions = bundle.read("CASE_RESULTS.json")
    same(len(completions),25,"case completion count")
    for row,completion in zip(rows,completions):
        t = planted[row["id"]]
        same(tuple(t[k] for k in ("ciphertext","L","s1","s2")),tuple(row[k] for k in ("ciphertext","L","s1","s2")),"truth/challenge parameters")
        result,saved,count = check_case(bundle,row,scores,completion)
        witnesses += count
        case = {"case":row["id"],"name":t["name"],"class":t["class"],"L":row["L"],"retained_witnesses":count,
                "completion":completion,"start_timings":[{"arm":s["arm"],"start":s["start"],"timing":s["timing"]} for s in result["starts"]]}
        for arm in ("primary","diagnostic"):
            nom = result["arms"][arm]
            top = saved[nom["best_state"]["state_id"]]
            matches = sum(a == b for a,b in zip(top["plaintext"],t["plaintext"])) if t["plaintext"] is not None else None
            starts = []
            for s in result["starts"]:
                if s["arm"] == arm:
                    b,e = saved[s["best"]["state_id"]],saved[s["final"]["state_id"]]
                    starts.append({"start":s["start"],"best_integer_score":b["integer_score"],"final_integer_score":e["integer_score"],
                        "best_matches":sum(a == c for a,c in zip(b["plaintext"],t["plaintext"])) if t["plaintext"] is not None else None,
                        "final_matches":sum(a == c for a,c in zip(e["plaintext"],t["plaintext"])) if t["plaintext"] is not None else None})
            case[arm] = {"integer_score":top["integer_score"],"matches":matches,"endpoints":{str(n):matches >= n if matches is not None else None for n in (80,90,95,97)},
                         "nominated":nom["nominated"],"winner_start":nom["winner_start"],"start_agreements":nom["agreements_to_winner"],"starts":starts}
            answers.append({"case":row["id"],"arm":arm,**nom})
        case["diagnostic_minus_primary_matches"] = case["diagnostic"]["matches"]-case["primary"]["matches"] if t["plaintext"] is not None else None
        reports.append(case)
        p.atomic(out/"PROGRESS.json",p.encode({"status":"RUNNING","evaluated_cases":len(reports),"verified_witnesses":witnesses}))
    same(bundle.read("ANSWERS.json"),answers,"aggregate arm winners")
    expected_counts = {"completed_cases":25,"completed_trajectories":100,"kernel_proposals":21620000,"acceptance_words":21620000,
        "proposal_types":[18248000,1091000,1140500,1140500],"outer_decisions":10000,"full_state_rows":witnesses,"arm_winners":50,"new_S105_calls":0}
    same(job["counts"],expected_counts,"whole job counts")
    same(bundle.read("PROGRESS.json"),{"status":"COMPLETE","counts":expected_counts},"whole job progress")
    report = {"schema":"r106-v2-evaluation-v1","status":"COMPLETE",**decision(reports),"cases":reports,
        "verified_witnesses":witnesses,"joint_freeze":bundle.commit,"joint_manifest_sha256":bundle.manifest_sha256,
        "model_sha256":p.MODEL_SHA,"registered_control_counts":CONTROL_COUNTS,"new_S105_calls":0,
        "scope":"EXPOSED_DEVELOPMENT_ONLY_NO_TARGET_OR_CONCEALED_CERTIFICATION",
        "independent_recount":"REQUIRED_SEPARATELY","transient_proposals_replayed":0,
        "resource_status":"PENDING_EVALUATION_WRAPPER","key_interpretation":"Equivalent keys allowed; plaintext and97-position witnesses are the endpoints"}
    p.write_once(out/"REPORT.json",p.encode(report))
    p.atomic(out/"PROGRESS.json",p.encode({"status":"COMPLETE","evaluated_cases":25,"verified_witnesses":witnesses}))
    return report
