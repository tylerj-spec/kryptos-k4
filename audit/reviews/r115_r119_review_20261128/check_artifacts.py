"""Saved-artifact checks for the partial ChatGPT review; no target computation.

Run from the repository. Source objects are pinned to the reviewed commit.
This consolidates the executed manifest/ancestry and saved-count checks;
zero-valued Counter keys are normalized as in the corrective check.
Ancestry does not establish when commits were pushed to a remote.
"""
import hashlib,json,subprocess,collections

COMMIT='0a8539a404c8de72de5cfcbb88f759c0e553b228'
def blob(p): return subprocess.check_output(['git','show',COMMIT+':'+p])
paths=['r115/PROTOCOL.sha256','r115/SOURCE.sha256','r115/run_v2/OUTPUTS.sha256']
for r in (114,118):
 paths += [f'r{r}/PROTOCOL.sha256',f'r{r}/SOURCE.sha256',f'r{r}/run_v1/OUTPUTS.sha256']
for r in (116,117,119):
 paths += [f'r{r}/PROTOCOL.sha256',f'r{r}/SOURCE.sha256',f'r{r}/holdout/GATE_FROZEN.sha256',f'r{r}/k4/FROZEN.sha256']
checks=[]
for m in paths:
 entries=[]
 for line in blob(m).decode().splitlines():
  if not line.strip():continue
  digest,p=line.split(maxsplit=1)
  if p.startswith('*'):p=p[1:]
  entries.append(hashlib.sha256(blob(p)).hexdigest()==digest)
 checks.append({'manifest':m,'entries':len(entries),'pass':all(entries)})
out={'reviewed_commit':COMMIT,'manifests':checks,'rounds':{}}
for r in (116,117,119):
 a=json.loads(blob(f'r{r}/k4/AGGREGATES.json'))
 c=json.loads(blob(f'r{r}/k4/CROSSCHECK.json'))
 rr={}
 if r==116:
  cnt=collections.defaultdict(collections.Counter)
  for k,v in a['K4_cells_L1_L2'].items():cnt[str(len(k.split(',')))][v]+=1
  rr['saved_cell_recount']=dict(cnt)
  rr['aggregate_equal']=all(all(cnt[L][v]==a['inputs'][0]['by_order'][L][v] for v in ('EXCL_DROP','EXCL','OPEN')) for L in cnt)
 else:
  rows=[{'cells':a['K4_cells'],'totals':a['inputs'][0]['totals']}] if r==117 else a['routes']
  cnt=collections.Counter();bad=[];noopen=0;period_open=collections.Counter()
  for i,row in enumerate(rows):
   rc=collections.Counter(row['cells'].values());cnt.update(rc)
   if any(rc[k]!=row['totals'][k] for k in ('EXCL_DROP','EXCL','OPEN')):bad.append(i)
   noopen+=rc.get('OPEN',0)==0
   for k,v in row['cells'].items():
    if v=='OPEN':period_open[k.split('|p=')[1]]+=1
  rr['saved_cell_recount']=dict(cnt)
  rr['aggregate_mismatch_rows']=bad
  if r==119:
   rr['routes_excluded']=noopen
   rr['periods_1_2_3_4_open']=[period_open[str(p)] for p in (1,2,3,4)]
 rr['recorded_crosscheck']={k:v for k,v in c.items() if isinstance(v,(str,int,float,bool))}
 out['rounds'][str(r)]=rr
order={116:['755b0e8','2e8b53d','c8bd391','61b7e78','d811115'],117:['97bc78f','ae50c98','2c7e4bf','bb0e108','d811115'],118:['707b8af','21e333a','266773b','d811115'],119:['9ba6dd7','d96e94e','421dfd5','b72038d','d811115']}
out['git_ancestry']={str(r):all(subprocess.call(['git','merge-base','--is-ancestor',a,b])==0 for a,b in zip(chain,chain[1:])) for r,chain in order.items()}
assert all(row['pass'] for row in checks)
assert all(out['git_ancestry'].values())
assert out['rounds']['116']['aggregate_equal']
assert not out['rounds']['117']['aggregate_mismatch_rows']
assert not out['rounds']['119']['aggregate_mismatch_rows']
out['status']='PASS'
print(json.dumps(out,indent=2))
